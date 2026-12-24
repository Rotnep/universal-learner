# Simulation & 3D Patterns (Zero-Failure Single-File)

Use these patterns whenever a lab includes a 3D scene (Biomechanics, Anatomy, Robotics), an animated time-stepping simulation (Action Potential, PID Control, Gradient Descent, Gait), or draggable SVG vector handles.

## 1. Synchronous Three.js r128 + OrbitControls + Theme Sync

Always load matching `0.128.0` synchronous scripts so sandboxed HTML previews never fail on ES module `importmap`.

```html
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
```

### Safe r128 Scene Bootstrapper

```js
function createThreeLabViewport(containerEl, onFrame) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 200);
  camera.position.set(0, 2.2, 5.5);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputEncoding = THREE.sRGBEncoding; // r128 API (do NOT use outputColorSpace)
  containerEl.innerHTML = "";
  containerEl.appendChild(renderer.domElement);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;

  // Neutral studio lighting
  const hemi = new THREE.HemisphereLight(0xffffff, 0x334155, 0.9);
  const dir = new THREE.DirectionalLight(0xffffff, 0.85);
  dir.position.set(4, 8, 6);
  scene.add(hemi, dir);

  function syncTheme() {
    const bg = getComputedStyle(document.documentElement).getPropertyValue("--bg-canvas").trim() || "#0F172A";
    scene.background = new THREE.Color(bg);
  }
  syncTheme();

  function resize() {
    const rect = containerEl.getBoundingClientRect();
    const w = Math.max(1, Math.round(rect.width));
    const h = Math.max(1, Math.round(rect.height));
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
  }
  const ro = new ResizeObserver(resize);
  ro.observe(containerEl);
  resize();

  let rafId = null;
  let lastTs = performance.now();
  function loop(now) {
    rafId = requestAnimationFrame(loop);
    const dt = Math.min((now - lastTs) / 1000, 0.05); // clamp dt <= 50ms
    lastTs = now;
    if (onFrame) onFrame(dt);
    controls.update();
    renderer.render(scene, camera);
  }
  rafId = requestAnimationFrame(loop);

  return {
    scene,
    camera,
    renderer,
    controls,
    syncTheme,
    dispose() {
      cancelAnimationFrame(rafId);
      ro.disconnect();
      controls.dispose();
      renderer.dispose();
    }
  };
}
```

### Three.js r128 Pitfalls to Avoid

- **Do NOT use r150+ APIs:** Use `renderer.outputEncoding = THREE.sRGBEncoding` (not `outputColorSpace`), and `THREE.CylinderGeometry` / `THREE.SphereGeometry` / `THREE.BoxGeometry` (avoid `CapsuleGeometry`, which was added in r139; build capsules from a cylinder + two end spheres in r128).
- **Theme Toggle Sync:** Call `viewport.syncTheme()` inside the Dark/Light toggle click handler so the 3D background updates immediately.
- **Reduced Motion:** Pause auto-rotation when `window.matchMedia("(prefers-reduced-motion: reduce)").matches` is true, while still allowing manual OrbitControls dragging.

## 2. Time-Travel Simulation Scrubber (Play / Pause / Step / Scrub)

For iterative or time-domain systems (Action Potential, PID Step Response, Gradient Descent, Gait Phases), precompute a discrete trajectory array `frames[0..N]` whenever parameters change. This guarantees instant backward/forward scrubbing with zero numerical drift.

```js
function createTimeTravelController(totalSteps, onRenderStep) {
  let step = 0;
  let playing = false;
  let rafId = null;
  let lastTs = 0;
  const stepsPerSec = 24;
  let acc = 0;

  function setStep(next) {
    step = Math.max(0, Math.min(totalSteps - 1, Math.round(next)));
    onRenderStep(step, playing);
  }

  function tick(ts) {
    if (!playing) return;
    const dt = Math.min((ts - lastTs) / 1000, 0.05); // prevent tab-switch jumps
    lastTs = ts;
    acc += dt * stepsPerSec;
    if (acc >= 1) {
      const advance = Math.floor(acc);
      acc -= advance;
      if (step + advance >= totalSteps - 1) {
        step = totalSteps - 1;
        playing = false;
        onRenderStep(step, false);
        return;
      }
      step += advance;
      onRenderStep(step, true);
    }
    rafId = requestAnimationFrame(tick);
  }

  return {
    play() {
      if (step >= totalSteps - 1) step = 0;
      playing = true;
      acc = 0;
      lastTs = performance.now();
      onRenderStep(step, true);
      rafId = requestAnimationFrame(tick);
    },
    pause() {
      playing = false;
      if (rafId) cancelAnimationFrame(rafId);
      onRenderStep(step, false);
    },
    toggle() { playing ? this.pause() : this.play(); },
    stepBy(delta) { this.pause(); setStep(step + delta); },
    scrubTo(idx) { this.pause(); setStep(idx); },
    reset() { this.pause(); setStep(0); },
    getStep: () => step
  };
}
```

## 3. Interactive SVG Pointer Coordinate Helper

When letting learners drag a force vector, fulcrum, or point directly on an inline `<svg viewBox="...">`, convert pointer events into exact SVG `viewBox` coordinates using `getScreenCTM().inverse()` so dragging stays accurate across every screen size and zoom level:

```js
function clientToSvgPoint(svgEl, clientX, clientY) {
  const pt = svgEl.createSVGPoint();
  pt.x = clientX;
  pt.y = clientY;
  const ctm = svgEl.getScreenCTM();
  return ctm ? pt.matrixTransform(ctm.inverse()) : { x: 0, y: 0 };
}
```

- Attach `pointerdown`, `pointermove`, and `pointerup` with `el.setPointerCapture(e.pointerId)` so dragging works identically with mouse, trackpad, and touch screens.
- Set `touch-action: none` on draggable SVG handles so mobile browsers do not hijack vertical drags for page scrolling.
