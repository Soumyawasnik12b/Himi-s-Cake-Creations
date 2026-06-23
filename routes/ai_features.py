"""Simple AI-like feature endpoints.

Implements:
- FAQ assistant: keyword matching over FAQ dataset (from routes/faq.py)
- Recommendations matcher: lightweight "people also liked" based on wishlist
- Personalized message generator: deterministic templates

These endpoints are intentionally simple (no external LLM), so the feature works out-of-the-box.
"""

from __future__ import annotations

import json
import os
import re
from collections import Counter
from datetime import datetime
from typing import Any, Dict, List, Tuple

from flask import Blueprint, jsonify, request, session
from utils import current_user_id


ai_bp = Blueprint("ai_features", __name__)


def _load_json(path: str, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def _tokenize(text: str) -> List[str]:
    text = text.lower()
    # keep words & numbers only
    tokens = re.findall(r"[a-z0-9]+", text)
    return [t for t in tokens if len(t) > 1]


def _score_query(query_tokens: List[str], doc_tokens: List[str]) -> float:
    if not query_tokens:
        return 0.0
    q = Counter(query_tokens)
    d = set(doc_tokens)
    # overlap score normalized by query size
    overlap = sum(1 for t in q.keys() if t in d)
    return overlap / max(1, len(set(query_tokens)))


def _faq_dataset() -> List[Dict[str, str]]:
    # Keep in sync with routes/faq.py; duplicated intentionally to avoid circular import.
    return [
        {
            "question": "How far in advance should I order?",
            "answer": "We recommend ordering at least 2-3 days in advance for regular cakes. For custom/wedding cakes, please order at least 1 week in advance to ensure availability.",
        },
        {
            "question": "Do you deliver?",
            "answer": "Yes! We provide free delivery within 5km for orders above ₹500. For orders below ₹500, a nominal delivery charge of ₹100 applies.",
        },
        {
            "question": "Can I customize my cake?",
            "answer": "Absolutely! We offer full customization - from flavour and size to design and decorations. Use our Custom Cake Builder or contact us directly.",
        },
        {
            "question": "What payment methods do you accept?",
            "answer": "We accept UPI, Bank Transfer, and all major credit/debit cards. You can also pay via UPI QR code.",
        },
        {
            "question": "How do I track my order?",
            "answer": "You will receive order confirmation via WhatsApp. Use your Order ID to track status on our website or contact us directly.",
        },
        {
            "question": "What is your cancellation policy?",
            "answer": "Orders can be cancelled 26 hours before the delivery date for full refund. For custom orders, cancellation charges may apply based on work completed.",
        },
        {
            "question": "Do you bake eggless cakes?",
            "answer": "Yes! Our Cakes are 100% Eggless.",
        },
        {
            "question": "How do I store the cake?",
            "answer": "Keep the cake in the refrigerator. Take the cake out just before cutting to maintain its structure and freshness. Avoid placing near strong-smelling food.",
        },
    ]


@ai_bp.route("/api/ai/faq", methods=["POST"])
def faq_answer():
    """FAQ assistant endpoint.

    Body: {"message": "..."}
    Returns: {success, answer, matched_question, confidence}
    """

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    dataset = _faq_dataset()
    q_tokens = _tokenize(message)

    best: Tuple[float, Dict[str, str]] | None = None
    for item in dataset:
        doc_tokens = _tokenize(item["question"] + " " + item["answer"])
        score = _score_query(q_tokens, doc_tokens)
        # keyword boosts
        if any(k in message.lower() for k in ["delivery", "deliver"]):
            if "deliver" in item["question"].lower():
                score += 0.25
        if any(k in message.lower() for k in ["eggless", "egg"]):
            if "egg" in item["question"].lower():
                score += 0.25
        if any(k in message.lower() for k in ["custom", "customize"]):
            if "custom" in item["question"].lower():
                score += 0.2
        if best is None or score > best[0]:
            best = (score, item)

    threshold = 0.12
    if best is None or best[0] < threshold:
        return jsonify(
            {
                "success": True,
                "answer": "I can help! Tell me: (1) delivery date/location, (2) cake type/customization, or (3) your order ID so I can guide you.",
                "matched_question": None,
                "confidence": best[0] if best else 0.0,
            }
        )

    confidence = min(1.0, best[0])
    return jsonify(
        {
            "success": True,
            "answer": best[1]["answer"],
            "matched_question": best[1]["question"],
            "confidence": confidence,
        }
    )


def _load_cakes() -> List[Dict[str, Any]]:
    base = os.path.join(os.path.dirname(__file__), "..", "data")
    # cakes_fixed.json exists in repo
    cakes = _load_json(os.path.join(base, "cakes_fixed.json"), [])
    if isinstance(cakes, dict) and "cakes" in cakes:
        return cakes["cakes"]
    if isinstance(cakes, list):
        return cakes
    return []


def _load_wishlist() -> Any:
    base = os.path.join(os.path.dirname(__file__), "..", "data")
    # wishlist.json exists in many versions; use if present
    wl = _load_json(os.path.join(base, "wishlist.json"), [])
    return wl if isinstance(wl, (dict, list)) else {}


def _normalize_id(x: Any) -> str:
    return str(x).strip()


@ai_bp.route("/api/ai/recommendations/simple", methods=["GET"])
def recs_simple():
    """People-also-liked style recommendations.

    Query params:
      - cake_id (optional)
      - limit (default 6)

    Strategy:
      - If cake_id given: return cakes with highest co-occurrence in wishlist rows.
      - Else: return trending (top liked by co-occurrence counts).

    Returns:
      {success, recommendations:[{id,name,price,description,image,category,reason}]}
    """

    limit = int(request.args.get("limit", 6))
    cake_id = request.args.get("cake_id")
    cakes = _load_cakes()
    uid = current_user_id()
    wl = _load_wishlist() if uid else {}

    # Build cake lookup
    cake_lookup = { _normalize_id(c.get("id")): c for c in cakes if isinstance(c, dict) }

    # wishlist schema is repo-dependent; handle common shapes:
    # - list of {user_id, item_ids:[...]}
    # - list of {user_id, cake_ids:[...]} etc.
    user_lists: List[List[str]] = []

    if isinstance(wl, dict):
        ids = wl.get(str(uid), [])
        if isinstance(ids, list):
            user_lists.append([_normalize_id(i) for i in ids])
    elif isinstance(wl, list):
        for row in wl:
            if not isinstance(row, dict) or str(row.get("user_id", "")) != str(uid):
                continue
            ids = None
            for key in ["item_ids", "cake_ids", "ids", "wishlist", "items"]:
                if key in row:
                    ids = row[key]
                    break
            if isinstance(ids, list):
                user_lists.append([_normalize_id(i) for i in ids])

    if not user_lists:
        # fallback: first N cakes
        recs = []
        for c in cakes[:limit]:
            recs.append(
                {
                    "id": c.get("id"),
                    "name": c.get("name"),
                    "price": c.get("price"),
                    "description": c.get("description"),
                    "image": c.get("image"),
                    "category": c.get("category"),
                    "reason": "Trending",
                    "score": 0,
                }
            )
        return jsonify({"success": True, "recommendations": recs[:limit]})

    # Co-occurrence counts
    co = Counter()
    trending = Counter()

    for ids in user_lists:
        uniq = list(dict.fromkeys(ids))
        for cid in uniq:
            trending[cid] += 1
        if cake_id is not None:
            cid_norm = _normalize_id(cake_id)
            if cid_norm in uniq:
                for other in uniq:
                    if other != cid_norm:
                        co[other] += 1

    if cake_id is not None:
        candidates = co.most_common(limit * 2)
    else:
        candidates = trending.most_common(limit * 2)

    recs = []
    seen = set()
    for cid, score in candidates:
        if cid in seen:
            continue
        seen.add(cid)
        if cid_norm := ( _normalize_id(cake_id) if cake_id is not None else None):
            if cake_id is not None and cid == cid_norm:
                continue
        cake = cake_lookup.get(cid)
        if not cake:
            continue
        recs.append(
            {
                "id": cake.get("id"),
                "name": cake.get("name"),
                "price": cake.get("price"),
                "description": cake.get("description"),
                "image": cake.get("image"),
                "category": cake.get("category"),
                "reason": "People also liked",
                "score": score,
            }
        )
        if len(recs) >= limit:
            break

    # If still empty, fill from trending cakes
    if len(recs) < limit:
        for c in cakes:
            cid = _normalize_id(c.get("id"))
            if cid in seen:
                continue
            if cake_id is not None and cid == _normalize_id(cake_id):
                continue
            recs.append(
                {
                    "id": c.get("id"),
                    "name": c.get("name"),
                    "price": c.get("price"),
                    "description": c.get("description"),
                    "image": c.get("image"),
                    "category": c.get("category"),
                    "reason": "Trending",
                    "score": 0,
                }
            )
            seen.add(cid)
            if len(recs) >= limit:
                break

    return jsonify({"success": True, "recommendations": recs})


@ai_bp.route("/api/ai/cake-message/generate", methods=["POST"])
def generate_message():
    """Generate cake inscription message.

    Body: {event, name, from_name?, tone?}
    """

    data = request.get_json(silent=True) or {}
    event = str(data.get("event", "birthday")).strip().lower()
    name = str(data.get("name", "")).strip()
    from_name = str(data.get("from_name", "")).strip()
    tone = str(data.get("tone", "sweet")).strip().lower()

    if not name:
        name = "Dear friend"

    # tone styles
    tone_prefix = {
        "sweet": "",
        "funny": "",
        "elegant": "",
    }.get(tone, "")

    variants: List[str] = []

    if event == "wedding":
        variants = [
            f"To {name} — may your days be filled with love and blessings.",
            f"Congratulations, {name}! Forever love & happiness.",
        ]
    elif event in {"anniversary", "marriage anniversary"}:
        variants = [
            f"Happy Anniversary, {name}! Thank you for years of love.",
            f"Wishing you many more beautiful years together, {name}.",
        ]
    elif event in {"graduation"}:
        variants = [
            f"Congratulations, {name}! Your hard work paid off!",
            f"Well done, {name}! Wishing you a bright future.",
        ]
    else:  # birthday default
        variants = [
            f"Happy Birthday, {name}! May your day be full of joy! 🎂",
            f"Warm wishes on your birthday, {name}! Celebrate big! ✨",
        ]

    # Apply from_name
    if from_name:
        variants = [v + f"\n— {from_name}" for v in variants]

    # Simple selection: first variant; could be improved with tone
    return jsonify({"success": True, "inscription": variants[0], "variants": variants})

