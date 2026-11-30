# Security, UX, and scalability review

This is a static HTML page. The spreadsheet workflow and translation sync helper are implemented separately; they do not add a server or change the page's visual component shapes.

## Findings to address before collecting real inquiries

- **Inquiry form is not a dependable submission service.** It uses a `mailto:` action with `method="post"`/`text/plain`. This relies on a visitor's mail client, gives no reliable delivery or validation feedback, and is not suitable for scaling or handling student data. Replace it with a maintained HTTPS form endpoint or backend. Validate and size-limit inputs on the server, use CSRF protection where applicable, rate-limit and spam-filter submissions, restrict access to stored submissions, and define retention/deletion practices. Browser validation alone is not security validation.
- **Visible contact details appear to be placeholders** (`wa.me/900000000000`, `advisor@yourcompany.com`, and a sample phone number). Confirm and update them before launch; otherwise visitors may send personal information to the wrong place.
- **Map popup HTML uses string construction and `innerHTML`.** Current labels and URLs are hard-coded, but this pattern becomes an injection risk if university/location data later comes from a CMS, sheet, or query parameter. Keep untrusted data out of HTML strings; build nodes with `textContent` and validate link schemes/hosts. Keep map tile and popup content sourced from trusted data.
- **Third-party dependencies and map tiles affect privacy, availability, and scale.** Leaflet is pinned to a version with SRI, which is good. Keep dependencies patched, audit the pinned versions periodically, and consider consent/privacy requirements for external fonts and tile requests. For higher traffic, use a tile provider with documented usage limits and an appropriate plan; do not assume public tile servers provide unlimited production capacity. Load the interactive map only when near the viewport or after user action, with a useful static/link fallback.
- **Static hosting headers matter.** Configure HTTPS, a restrictive Content-Security-Policy (including explicit script/style/font/image/frame/connect sources), `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and an appropriate `Permissions-Policy` at the host/CDN. CSP must account for the page's current inline scripts/styles before enabling it; prefer externalized assets and nonces/hashes rather than `unsafe-inline` where feasible.

## UX and performance follow-ups

- Keep the existing component shapes; refine spacing, contrast, hover/focus feedback, and responsive wrapping rather than replacing layout primitives.
- Add `aria-controls` to the mobile menu toggle, keep `aria-expanded` in sync, close the menu on Escape and after navigation, and test visible focus and keyboard operation.
- Add intrinsic `width`/`height` to logo images to reduce layout shift. Use `loading="lazy"`/`decoding="async"` for below-the-fold images; do not lazy-load the main logo or other above-the-fold content.
- Offer a user-visible pause control for the continuously animated program carousel and disable it under `prefers-reduced-motion`; hover-only pause is not sufficient for touch or keyboard users.
- Use responsive image formats/sizes for the large PNG assets and compress them after visually checking quality.
- Track page weight, real-user loading performance, form success/error rates, and map/provider availability. Keep page copy in the spreadsheet workflow and move to a CMS only if editing volume/approval needs justify it.

## Scope

The current change adds the spreadsheet-to-HTML editing workflow and documents these verified risks and follow-ups. The application-specific form endpoint, host security headers, contact details, and interaction/accessibility refinements need deployment/owner decisions and should not be claimed as fixed by a static-only content tooling change.
