import { radii } from "./model.mjs";

// A golden-angle spiral gives equal area to each dot. Cache the bracketing
// samples and interpolation weights once for both particles and every frame.
const count = 1900;
const dots = Array.from({ length: count }, (_, i) => {
  const r = Math.sqrt((i + 0.5) / count),
    theta = i * Math.PI * (3 - Math.sqrt(5));
  const hi = radii.findIndex((node) => node >= r),
    lo = Math.max(0, hi - 1);
  const weight = hi ? (r - radii[lo]) / (radii[hi] - radii[lo]) : 0;
  return {
    x: 84 * r * Math.cos(theta),
    y: 84 * r * Math.sin(theta),
    hi,
    lo,
    weight,
  };
});

export function drawElectrode(electrode, values, boost = false) {
  const [inner, surface] = electrode.querySelectorAll(".values span");
  inner.textContent = `Inner ${(values[0] * 100).toFixed(1)}%`;
  surface.textContent = `Surface ${(values.at(-1) * 100).toFixed(1)}%`;
  drawParticle(electrode.querySelector("canvas"), values, boost);
}

function drawParticle(canvas, values, boost) {
  const ctx = canvas.getContext("2d");
  ctx.setTransform(3, 0, 0, 3, 300, 300);
  ctx.clearRect(-100, -100, 200, 200);
  ctx.fillStyle = ctx.strokeStyle = getComputedStyle(canvas).color;
  ctx.lineWidth = 0.65;

  // Only dot area is magnified. Never rescale readings, CSV or model state.
  const midpoint = (values[0] + values.at(-1)) / 2;
  ctx.beginPath();
  for (const { x, y, lo, hi, weight } of dots) {
    const fraction = values[lo] + weight * (values[hi] - values[lo]);
    // Smooth saturation prevents a magnified low concentration from looking empty.
    const delta = fraction - midpoint;
    const room = delta < 0 ? midpoint : 1 - midpoint;
    const area =
      boost && room > 0
        ? midpoint + room * Math.tanh((4 * delta) / room)
        : fraction;
    const radius = 1.88 * Math.sqrt(area);
    ctx.moveTo(x + radius, y);
    ctx.arc(x, y, radius, 0, Math.PI * 2);
  }
  ctx.fill();
  ctx.beginPath();
  for (let i = 0; i < 120; i++) {
    const a = (i * Math.PI) / 60;
    ctx.moveTo(89 * Math.cos(a), 89 * Math.sin(a));
    const r = i % 10 === 0 ? 96 : i % 5 === 0 ? 93 : 91;
    ctx.lineTo(r * Math.cos(a), r * Math.sin(a));
  }
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(0, 0, 86, 0, Math.PI * 2);
  ctx.stroke();
  ctx.globalAlpha = 0.35;
  for (const r of radii.slice(0, 4)) {
    ctx.beginPath();
    ctx.arc(0, 0, r * 84, 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
}
