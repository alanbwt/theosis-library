# Redesign review (2026-11-13)

Independent read-only review of the new discovery pages (home, atlas, timeline, library facets, paths)
with headless Chromium at desktop and 390px. All findings fixed the same day.

| # | Finding | Fix |
|---|---------|-----|
| 1 | Reflected XSS on /library/: the unmatched query, author/title, snippet and section ref went into innerHTML unescaped, and `?q=` searched on load (older search.js) | Everything escaped; snippet escaped before `<mark>`; hrefs URI-encoded |
| 2 | Pin clicks zoomed to 1.5x instead of 2.6x and zoomed out on repeat clicks (box sized from the full stage, fitted into the narrower visible part) | View set directly: scale clamped to 2.6x-6x, pin centred in the visible part |
| 3 | Map jumped after a pinch when one finger lifted (stale drag origin) | Drag origin reset to the remaining finger |
| 4 | Any resize (phone URL bar) reset a zoomed map and rebuilt the panel | Height-only jitter ignored; real resizes keep the same centre and relative zoom |
| 5 | Timeline drag starting on a tile did nothing (native image drag) and could leave a stuck drag | `draggable=false`, `dragstart` cancelled, `pointercancel` and button state handled |
| 6 | Keyboard: tabbing to off-screen pins scrolled the clipped stage; hidden Ashoka sites were tabbable; place headers were click-only divs; the whole panel was `aria-live` | Stage scroll pinned to 0 and focused pins panned into view; hidden sites `visibility:hidden`; headers are buttons; focus moves to the panel heading instead |
| 7 | Home search suggestions vanished when tabbed to | Hidden on `focusout` only when focus leaves the search |
| 8 | Index loaded on focus; library built it synchronously; a failed load broke search until reload | Loaded on the first real query; `addAllAsync` on both pages; failed loads retry |
| 9 | Phone lane labels showed first words ("The", "Canaan"); not recomputed on rotation | Short labels in data/atlas.json; recomputed on width change |
| 10 | `color-mix` without fallback (older Safari/Firefox drop the declaration) | Plain fallbacks before each |
| - | Safari trackpad pinch arrives as gesture events | `gesturestart/change/end` zoom the map |

Also from in-house checks: label decluttering, non-scaling coastlines at zoom, map compositing during drags,
contrast of the faintest label colour raised to about 4.8:1, real 404 page (unknown URLs used to fall back to
the homepage), composition and copy dates shown together where they differ.
