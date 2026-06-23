# Cake Builder Improvements TODO
## Status: [ ] 0/14 Complete

### Step 1: Create this TODO.md [COMPLETED]

### Priority 1: Critical Fixes (UI/Validation)
**2. [✅] Fix tier-size validation data attrs in customize.html**  
   - Added proper min_lb/max_lb for tiers (single:0.5-5, etc.)
   - JS validateTierForSize() now functional


**3. [ ] Add backend /api/customize/validate endpoint in routes/customize.py**

### Priority 2: Premium UI/UX Polish
**4. [ ] Enhance CSS for richer look**  
   - Gold/metallic accents, better shadows/gradients
   - Premium animations (particle effects?)

**5. [ ] Improve preview (dynamic colors based on flavour)**

**6. [ ] Add loading states/spinners all buttons/AI calls**

**7. [ ] Better mobile: full-width buttons, touch-friendly**

### Priority 3: AI Integration (Max Usage w/ Fallbacks)
**8. [ ] Integrate AI design generator button in Step 4**

**9. [ ] Add AI chat helper bubble**

**10. [ ] Reference image upload + AI analysis in Step 4**

**11. [ ] AI image preview generator (w/ OpenAI fallback msg)**

**12. [ ] /api/customize/options JSON endpoint**

### Priority 4: Advanced Features
**13. [ ] Save draft to localStorage/session**

**14. [ ] Accessibility: ARIA, keyboard nav, screen reader**

### Testing
**15. [ ] Test all steps, AI (no key=graceful fail), mobile**

## Commands:
- View: http://127.0.0.1:5000/customize
- Check console for JS errors

Next: Complete Step 2 (edit HTML validation attrs)

