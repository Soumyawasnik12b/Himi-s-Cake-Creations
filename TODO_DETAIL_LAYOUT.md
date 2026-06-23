# TODO - Fix Cupcake Product Detail Page (cake_detail.html)

- [ ] Implement premium, stable layout: fixed-height hero/banner (max ~500px) with overflow hidden.
- [ ] Ensure product details block starts below hero (no overlap). Use proper stacking context (z-index/position/overflow).
- [ ] Replace current 2-column section logic with responsive grid:
  - Left: product image
  - Right: product title/description + order form
- [ ] Add a semi-transparent blurred background behind the order form.
- [ ] Fix recommendation cards:
  - Ensure cards include image (with object-fit cover)
  - Add consistent spacing and typography
  - Equal-height cards + hover animation
- [ ] Prevent footer overlap by enforcing section padding/margins and removing absolute/negative layouts.
- [ ] Improve text contrast for any image-backed/gradient area.
- [ ] Add responsive tweaks (tablet/mobile) so all sections flow vertically and remain readable.
- [ ] Do not remove existing Flask/Jinja logic; keep order form fields and JS pricing logic intact.

