# CMS design options

Existing pages retain their default styles. In Site pages → Homepage → Homepage hero design, choose static, parallax, panorama or slideshow; left/center/right alignment; and standard/compact/full viewport height. To add slideshow photos, use Gallery items → Add and select Homepage slideshow photo 2, 3 or 4 in Website slot; publish the item. The page hero image remains the first photo. Motion is disabled for reduced-motion users; slides have manual navigation and pause controls.

On any CMS-managed page choose Card grid, Expandable information or Centered editorial section. Enter one bullet per line; cards and accordions accept Title | Description. Existing five types remain supported. Enable Use CMS layout only where replacing the built-in page body is desired.

Release: run backend migrations and tests, build frontend with VITE_API_URL, verify public API fields, verify all routes and responsive layouts in a preview, then release. No production migration is executed by this branch.
