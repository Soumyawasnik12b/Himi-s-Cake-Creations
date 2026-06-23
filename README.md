# HimI's Cake Creations

A Flask-based web application for end-to-end bakery ordering and “lightweight personalization”. Users can browse the cake catalog, customize cakes, save items in a wishlist, place orders, and track order status. The system persists operational data (inventory, users, wishlist, orders, coupons/tickets/refunds) using JSON-backed storage and renders pages with Jinja templates. An admin dashboard provides operational visibility and management across inventory, orders, payments, settings, customers, and reports.

## Research-oriented framing
This project demonstrates a practical architecture for (1) customer-facing workflows (browse → customize → wishlist → checkout → confirmation → tracking) and (2) supporting operations (admin views and JSON state management). It also includes modular research hooks for AI-style extensions (retrieval/assistant, recommendation matching, personalized inscription generation), captured in dedicated routes and documentation/TODOs.

## Tech stack
- Python, Flask (routes/blueprints)
- Jinja templates (templates/)
- Static assets: JavaScript/CSS (static/)
- JSON data persistence (data/)
- Offline PWA assets (static/sw.js, static/manifest.json) if enabled

## Run locally
1. Ensure you have Python 3 installed.
2. From the project folder, run:
   - `run_website.bat`
3. Open the printed local URL in your browser.

## Evaluation & evidence (testing checklist)
At the time of this submission, no automated test suite has been executed in this chat. For evaluation readiness, verify:
- **Backend stability:** server startup; core routes render without template/runtime errors.
- **Critical customer journey:** browse/gallery → customize → wishlist persistence → order summary → order confirmed → order tracking.
- **Admin validation:** load at least one admin read page (e.g., inventory/orders) without failures.
Recommended deeper work: perform **Thorough testing** by exercising every page/section and every endpoint with happy-path + error-path + edge-case checks (including curl where APIs exist).

## Known limitations / future work
The repository includes extensive `TODO*.md` files that document known issues and next improvements. Treat them as the project’s roadmap for reliability, UX polish, and feature completeness.
