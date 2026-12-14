# TerraPulse

An interactive 3D atlas of the climate record, 1950–2024. One HTML file, no build step,
no runtime API calls — a Three.js globe driven by a pre-baked climate series.

**Live:** [terrapulse-atlas.pages.dev](https://terrapulse-atlas.pages.dev)

[![Live demo](https://img.shields.io/badge/live-terrapulse--atlas.pages.dev-5ce1ff?style=flat-square)](https://terrapulse-atlas.pages.dev)
[![verify](https://github.com/iftakharH/terrapulse/actions/workflows/verify.yml/badge.svg)](https://github.com/iftakharH/terrapulse/actions/workflows/verify.yml)
![Three.js r170](https://img.shields.io/badge/three.js-r170-0b1220?style=flat-square)
![No build step](https://img.shields.io/badge/build-none-2ea44f?style=flat-square)
![MIT](https://img.shields.io/badge/licence-MIT-2ea44f?style=flat-square)

![TerraPulse at 2024](assets/screenshot-desktop.webp)

## What it does

- Four indicators on one living globe: atmospheric CO₂, global temperature anomaly,
  Arctic sea-ice minimum and global forest cover.
- Scrub, play or jump through 20 key-year anchors; every visual interpolates smoothly.
- A **six-chapter guided tour** with cinematic camera moves, chapter dots and auto-advance
  (pause, step or leave at any time).
- A **first-run welcome** that explains the three visual encodings and offers the tour.
- A **data appendix** in the About dialog lists the full series, with a JSON download.
- A **shareable URL** (`?year=2015`) and a copy-link button.
- Playback speed control (1× / 2× / 4×).
- Six narrative bands with per-layer readouts, pre-written (no runtime AI).

## Run it locally

Any static file server works. From this folder:

```bash
npx serve .          # or: npx --yes serve .
# or
python -m http.server 4173
```

Then open <http://localhost:4173>.

> Opening `index.html` directly over `file://` also works: the atlas falls back to an
> embedded copy of the climate series when `data/climate.json` cannot be fetched.

## Deploy to Cloudflare Pages (free)

Live: **https://terrapulse-atlas.pages.dev** — classic Pages on the free plan, no custom
domain.

```bash
python scripts/package_site.py
npx wrangler login                       # once, if not already authenticated
npx wrangler pages deploy dist --project-name terrapulse-atlas --branch main
```

`package_site.py` copies only the runtime files into `dist/` (HTML, data, assets, headers,
manifest, robots, sitemap, 404). Documentation and scripts stay out of the upload.

On a brand-new account, create the project first:

```bash
npx wrangler pages project create terrapulse-atlas --production-branch main --force
```

> Wrangler 4.17x delegates `pages` commands to Cloudflare Workers by default and fails for
> a static-only folder. `--force` on **create** stays on classic Pages and gives the
> `*.pages.dev` URL. The project now exists, so later deploys do not need it.

### After a URL change

If the project or domain changes, refresh the absolute metadata and deploy again:

```bash
python scripts/set_site_url.py --url https://<project>.pages.dev
python scripts/package_site.py
npx wrangler pages deploy dist --project-name <project> --branch main
```

`set_site_url.py` updates `og:image`, `twitter:image`, `og:url`, the canonical link,
`sitemap.xml` and the `Sitemap:` line in `robots.txt`.

**Dashboard alternative:** create a Pages project, upload the contents of `dist/`, and use
the assigned `*.pages.dev` URL.

No environment variables, no server, no database. Everything runs in the browser.

### Preview deployments

```bash
npx wrangler pages deploy dist --project-name terrapulse-atlas --branch preview
```

Preview URLs look like `https://preview.terrapulse-atlas.pages.dev`; keep the production
metadata pointed at the production URL.

## Controls

| Input | Action |
| --- | --- |
| Drag / one-finger drag | Rotate the globe |
| Scroll / pinch | Zoom |
| Timeline slider | Scrub 1950 → 2024 |
| Play button / `Space` | Animate the timeline |
| Tour button / `T` | Start or leave the guided tour |
| `1×` button / `S` | Playback speed 1× → 2× → 4× |
| Decade ticks | Jump to that year |
| Layer chips / `1`–`4` | Toggle CO₂ shell, ice, forest aura, clouds |
| Vital cards | Reveal and focus that indicator's layer |
| `←` `→` | Step one year (during the tour: previous / next chapter) |
| `Space` during tour | Pause or resume auto-advance |
| Share icon | Copy a link to the current year |
| Reset icon | Return the camera to the intro framing |
| `Esc` | Close the About dialog, welcome or tour |

## Guided tour

Six chapters, each moving the camera and the year together:

1. **1950 · A world before the curve** — 311 ppm, a full globe.
2. **1979 · The satellites switch on** — tilt to the Arctic.
3. **1998 · The first spike** — the El Niño year.
4. **2012 · The ice gives way** — close on the September record low.
5. **2016 · The hottest year, then** — back to the full globe.
6. **2024 · The choice** — pull back to the present.

Chapters advance every 9 seconds, stop at the last, and can be paused, stepped or left
from the strip inside the narrative panel. The camera is driven by GSAP spherical tweens;
`prefers-reduced-motion` makes the moves instant and disables auto-advance. Leaving the
tour restores the normal narrative and the default framing.

![The guided tour at the 2012 Arctic chapter](assets/screenshot-tour.webp)

## Project structure

```
index.html            All markup, CSS, shaders and JS (single file)
404.html              Styled not-found page (served by Pages for unknown paths)
data/climate.json     Pre-baked climate series + sources metadata
assets/               Icons, OG image and README screenshots (generated)
site.webmanifest      Installable-app manifest
robots.txt            Crawler policy + sitemap reference
sitemap.xml           Generated by scripts/set_site_url.py
_headers              Cloudflare Pages security & cache headers
scripts/package_site.py  Packages the runtime files into dist/ for deployment
scripts/set_site_url.py  Rewrites canonical/OG/sitemap URLs after deploy
scripts/check.mjs        Zero-dependency data/syntax/asset checks (also CI)
scripts/make_assets.py   Regenerates icons, OG and screenshots (Pillow, optional)
.github/workflows/verify.yml  CI: runs scripts/check.mjs on push and PR
dist/                 Generated deployment folder (git-ignored)
LICENSE               MIT
README.md             This file
```

Textures are loaded from unpkg (three-globe example assets) and the libraries from
jsDelivr / Google Fonts. Procedural fallbacks (a noise-based planet, a generated cloud
map, a canvas topology map) are built at runtime, so the scene still renders if any
CDN image is blocked.

## Sharing & installing

- **Share card** — *About → Save share card* composes a 1200×630 PNG from the live WebGL
  frame, the year and the four values, then downloads it as `terrapulse-<year>.png`.
- **Copy year link** — the topbar link icon copies a `?year=` URL. The address bar updates
  as the timeline moves.
- **Installable** — `site.webmanifest`, 192/512/maskable icons and an Apple touch icon
  are included; supported browsers can add TerraPulse to the home screen.
- **Rich previews** — Open Graph and Twitter tags point at `assets/og.jpg`; a `WebApplication`
  JSON-LD block describes the app.
- **Regenerate assets** (optional):
  `python scripts/make_assets.py --og shot.png --shots desktop.png mobile.png tour.png`

## Data schema

`data/climate.json` is fetched once at boot and never refreshed from a live API.

```json
{
  "meta": {
    "title": "TerraPulse Climate Series",
    "version": "1.1.0",
    "period": { "start": 1950, "end": 2024, "step": "irregular key years", "interpolation": "linear" },
    "units": { "co2": "ppm", "temp": "°C", "ice": "million km²", "forest": "million km²" },
    "baseline": { "year": 1950, "co2": 311.3, "temp": -0.17, "ice": 7.6, "forest": 47.9 },
    "sources": [ { "metric": "co2", "name": "…", "url": "…" } ]
  },
  "series": [
    { "year": 1950, "co2": 311.3, "temp": -0.17, "ice": 7.60, "forest": 47.9 },
    { "year": 2012, "co2": 393.8, "temp": 0.65, "ice": 3.57, "forest": 41.0 }
  ]
}
```

- `series` must contain at least four objects with numeric `year`, `co2`, `temp`, `ice`
  and `forest`. Rows are sorted and linearly interpolated between anchors.
- Anchor years are irregular, so the chart can include event years (1998, 2012, 2016, 2023)
  rather than forcing a five-year grid.
- `meta` is informational. Sources are also listed in the in-app About dialog.

Data notes: CO₂ from the NOAA/GML Mauna Loa record spliced with ice cores; temperature
anomaly from NASA GISTEMP v4 against the 1951–1980 baseline; Arctic sea ice is the NSIDC
September minimum; forest cover is anchored to the FAO FRA 2020 series for 1990–2020, with
pre-1990 values reconstructed. Values are rounded for visualisation, and pre-satellite
sea-ice / pre-1990 forest figures are indicative reconstructions, not direct observations.
This is a storytelling visualisation, not a scientific instrument.

## Visual system

- **Earth** — custom shader: day/night blend, city lights, ocean sun-glint, terrain relief,
  Fresnel atmosphere and a temperature-driven warming tint.
- **CO₂ shell** — 14,000 additive points; density, thickness, point size and colour
  respond to atmospheric CO₂.
- **Ice caps** — custom spherical-cap geometry displaced on the GPU; the Arctic cap's
  vertical extent tracks the September sea-ice minimum. The Antarctic cap is illustrative.
- **Forest aura** — additive land overlay with an organic mask and travelling pulse,
  dimming toward amber as forest cover falls.
- **Clouds** — a procedurally generated seamless cloud map on a slowly rotating shell.
- **Post-processing** — EffectComposer + OutputPass for consistent tone mapping, with a
  restrained UnrealBloom pass on larger screens.

## Accessibility

- The full 20-row dataset is available as a semantic **table** in the About dialog
  (`<caption>`, `scope` headers, current-row highlight) and as a **JSON download**.
- A visually hidden `aria-live` region announces the year and all four values once
  scrubbing settles.
- Keyboard-first controls (`Space`, arrows, `1`–`4`, `S`, `T`, `Esc`).
- The welcome, tour and About dialog are all keyboard-navigable; dialogs trap focus with
  `inert`, move focus in, and return it to their trigger.
- The guided tour is also fully operable from the narrative panel (previous, pause/play,
  next, exit, chapter dots).
- The dialog traps focus with `inert`, returns focus to the trigger, and has a second
  Close action at the bottom of long content.
- `prefers-reduced-motion` skips the intro, auto-rotation and grain.
- The globe is decorative; every number is readable without it.

## Reliability & performance

- **Quality tiers:** low-core/low-memory devices get a reduced pixel ratio, no bloom and
  lighter backdrop blur (`is-low-power`).
- **Failure paths:** missing textures fall back to procedural maps; the data falls back to
  the embedded series; a lost WebGL context shows a reload card; a failed CDN boot shows
  a retry banner; the boot warning clears itself if boot eventually succeeds.
- **Shareable state:** the current year is written to `?year=` with `replaceState`
  (guarded for `file://`).
- **Resize:** coalesced (120 ms) plus `visualViewport` observation for mobile URL bars.

## Responsive behaviour

- HUD panels anchor to a **measured topbar offset** (`--hud-top`), so safe-area insets,
  font loading and larger touch targets cannot cause overlaps.
- Breakpoints: ≥1600 (wide), ≤1180, ≤980 (tablet/phone), ≤640, ≤380, short portrait
  (≤700 h), landscape phones (≤560 h), short desktop (≤720 h), very short (≤640 h).
- Touch: 44 px play button, 34 px slider, 38 px icon buttons, scrollable layer chips.
- Safe-area insets on all four edges; the stage uses `100dvh`.
- Landscape phones switch to side-by-side story/vitals panels.
- On very short screens the decorative sparklines are dropped before any panel can collide.
- Tested at 1920×1080, 1440×900, 1024×600, 1024×560, 1024×1366, 844×390, 768×1024,
  390×844, 360×640 and 320×568.

<img src="assets/screenshot-mobile.webp" alt="TerraPulse on a 390px phone" width="300" />

## Checks

```bash
node scripts/check.mjs
```

Validates the 20-row climate series, the inline module's syntax, local asset references
and the files required by the deployment. The same command runs in GitHub Actions on every
push and pull request (`.github/workflows/verify.yml`).

## Debug / demo parameters

| Query | Effect |
| --- | --- |
| `?intro=0` | Skip the fly-in (also used for reduced-motion users) |
| `?welcome=1` | Force the first-run welcome even if already dismissed |
| `?year=2024` | Start on a given year |
| `?bloom=0` | Disable the bloom pass |
| `?debug=1` | Expose a read-only `window.__tp` handle for inspection |

## Limitations

- Values are rounded and interpolated; this is an editorial visualisation, not a research tool.
- The Antarctic cap and the cloud layer are decorative.
- Land detection for the forest aura is derived from the day texture, not a land-cover dataset.
- Libraries and textures depend on public CDNs. Import-map modules cannot carry SRI, so
  versions are pinned and the CSP restricts script sources.
- No offline caching beyond the embedded data fallback.

## Licence

Code: MIT (see `LICENSE`). Earth imagery: NASA Blue Marble / city lights via the
`three-globe` examples. Narrative copy is original editorial text and is not generated
at runtime.
