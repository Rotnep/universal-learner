# Single-File Lab Kit & QA Checklist

Use this clean-room kit to build fast, reliable, zero-dependency single-file HTML labs that render sharply in both Dark and Light modes with full Thai and English typography.

## 1. Semantic Scientific Workbench Tokens

Include this CSS token block at the top of `<style>` so every lab shares a cohesive, trademark-free visual identity with one-click Dark/Light switching:

```css
:root {
  /* Dark Slate Workbench (Default) */
  --bg-canvas: #0F172A;
  --bg-surface: #1E293B;
  --bg-elevated: #273549;
  --border-subtle: rgba(148, 163, 184, 0.22);
  --text-primary: #F8FAFC;
  --text-secondary: #94A3B8;

  /* Semantic Learning Signals */
  --sig-normal: #10B981;     /* Normal physiology, correct, completed */
  --sig-pathology: #F43F5E;  /* Pathology, error, instability, failure */
  --sig-control: #0EA5E9;    /* User control, intervention, active step */
  --sig-threshold: #F59E0B;  /* Threshold, hint, clinical red flag */

  /* Typography */
  --font-sans: "IBM Plex Sans Thai", "Inter", system-ui, -apple-system, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
  --radius-md: 12px;
  --radius-sm: 8px;
}

[data-theme="light"] {
  --bg-canvas: #F8FAFC;
  --bg-surface: #FFFFFF;
  --bg-elevated: #F1F5F9;
  --border-subtle: rgba(15, 23, 42, 0.12);
  --text-primary: #0F172A;
  --text-secondary: #475569;
}
```

## 2. Clean-Room Single-File HTML Skeleton

Load only SIL OFL Google Fonts and synchronous MIT/ISC scripts when needed. Avoid ES module `importmap` declarations so previews never fail to resolve bare specifiers.

```html
<!DOCTYPE html>
<html lang="th" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Eureka Lab - Topic Name</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet" />
  <!-- Optional synchronous libraries (load ONLY if needed by the archetype):
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  -->
</head>
```

### Layout Rules

- **Top Header Bar:** Lab title, compact 4-stage progress pills (`1. Mechanism`, `2. Sandbox`, `3. Check`, `4. Apply`), Reset button, and Dark/Light theme toggle.
- **Two-Column Workbench (Desktop >= 960px):** Left/top panel holds the interactive SVG/Canvas/3D viewport and live numeric KPIs; right/side panel holds parameter sliders, Normal-vs-Pathology presets, and causal callouts. Stack cleanly into a single column on mobile (`< 960px`).
- **Reading Comfort:** Cap prose blocks at `68ch` (`max-width: 720px`) with `line-height: 1.7` so Thai diacritics and tone marks never clip or collide.

## 3. HiDPI Canvas & Responsive Resize Helper

Always wrap HTML5 `<canvas>` rendering with `devicePixelRatio` scaling and `ResizeObserver` so curves and axis labels stay crisp on Retina/HiDPI displays and never distort on window resize:

```js
function setupHiDPICanvas(canvas, drawFn) {
  const ctx = canvas.getContext("2d");
  let cssWidth = 0;
  let cssHeight = 0;

  function resizeAndDraw() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    cssWidth = Math.max(1, Math.round(rect.width));
    cssHeight = Math.max(1, Math.round(rect.height));
    if (canvas.width !== Math.round(cssWidth * dpr) || canvas.height !== Math.round(cssHeight * dpr)) {
      canvas.width = Math.round(cssWidth * dpr);
      canvas.height = Math.round(cssHeight * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    drawFn(ctx, cssWidth, cssHeight);
  }

  const ro = new ResizeObserver(resizeAndDraw);
  ro.observe(canvas);
  return { redraw: () => resizeAndDraw(), disconnect: () => ro.disconnect() };
}
```

## 4. Lightweight State Persistence (localStorage + URL Hash)

Include a small helper so learners keep their progress across reloads and can share exact parameter configurations:

```js
const LAB_KEY = "eureka_lab_<topic_slug>";

function saveProgress(patch) {
  const prev = JSON.parse(localStorage.getItem(LAB_KEY) || "{}");
  localStorage.setItem(LAB_KEY, JSON.stringify({ ...prev, ...patch, updatedAt: Date.now() }));
}

function syncParamsToHash(params) {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => sp.set(k, String(v)));
  history.replaceState(null, "", "#" + sp.toString());
}

function readParamsFromHash(defaults) {
  const sp = new URLSearchParams(location.hash.slice(1));
  const out = { ...defaults };
  for (const k of Object.keys(defaults)) {
    if (sp.has(k)) {
      const raw = sp.get(k);
      out[k] = typeof defaults[k] === "number" ? Number(raw) : raw === "true" ? true : raw === "false" ? false : raw;
    }
  }
  return out;
}
```

## 5. Pre-Output QA Gate

Run `python3 scripts/verify_lab_html.py <output.html>` and confirm exit code 0 before presenting the lab to the user (use `python` on Windows if `python3` is unavailable). Also verify:

- [ ] **Mechanism-First Flow:** Causal explanation and Normal-vs-Perturbed comparison appear before the quiz/micro-check.
- [ ] **Real Live Math/Visuals:** Every slider, preset, and toggle visibly updates the simulation and KPIs within 100ms with accurate units and equations verified at min/max/preset bounds.
- [ ] **HiDPI & Responsive:** Canvas charts use `setupHiDPICanvas`, Dark/Light toggle updates HTML and Canvas/SVG colors, and `prefers-reduced-motion` is respected.
- [ ] **Clean-Room & Preview Safety:** Zero `importmap`, zero third-party corporate design-system marks, and Thai Google Font loaded whenever Thai text is present.
