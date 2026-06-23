# TODO: Fix product details page layout (image + card alignment)

- [ ] Identify which CSS (Bootstrap overrides / page inline styles / global styles) is affecting `.cake-detail-section` row layout.
- [ ] Update `templates/cake_detail_fixed.html` styles to ensure the top image + details are centered as a single balanced row on desktop.
- [ ] Remove excessive horizontal padding that pushes image left and card right (e.g., replace `container`/`container-fluid px-5` combos).
- [ ] Implement modern flex/grid layout for the hero row:
  - image and info stay in same row on desktop
  - reduce whitespace between them
  - center whole container
- [ ] Ensure responsiveness:
  - stack on mobile with appropriate spacing
  - maintain readable font sizes
- [ ] Keep existing colors/fonts/fonts/icons and order form logic unchanged.
- [ ] Verify recommendations section spacing remains unaffected.

