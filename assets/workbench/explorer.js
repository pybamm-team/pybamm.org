import { createModel } from "./model.mjs";
import { drawElectrode } from "./particles.js";

const bench = document.querySelector(".explorer");
const $ = (selector) => bench.querySelector(selector);

// Chen2020's nominal capacity, which defines 1C.
const CAPACITY = 5;
const CUTOFF = 2.5;
// The frame of scripts/battery_modelling_charts.py, so the fallback image and this chart line up.
const [W, H, LEFT, RIGHT, TOP, BOTTOM, Q_MAX] = [
  600, 226, 46, 20, 36, 52, 5.25,
];
const x = (q) => LEFT + (q / Q_MAX) * (W - LEFT - RIGHT);
const y = (v) => TOP + ((4.2 - v) / 1.8) * (H - TOP - BOTTOM);
const minutes = (t) => (t / 60).toFixed(1) + " min";

// Discharge at a constant rate and stop at the cut-off, interpolating the last second.
function discharge(solve, rate) {
  // The model takes one rate per minute. Allow 10% beyond the nominal run time.
  const readings = solve(Array(Math.ceil(66 / rate)).fill(rate));
  const end = readings.findIndex(({ voltage }) => voltage <= CUTOFF);
  if (end < 1) throw new Error(`No cut-off at ${rate}C`);
  const point = (t, { voltage, negative, positive }) => ({
    t,
    q: (rate * CAPACITY * t) / 3600,
    voltage,
    negative,
    positive,
  });
  const before = readings[end - 1],
    after = readings[end];
  const f = (before.voltage - CUTOFF) / (before.voltage - after.voltage);
  const lerp = (a, b) => a.map((value, i) => value + f * (b[i] - value));
  return [
    ...readings.slice(0, end).map((reading, t) => point(t, reading)),
    point(end - 1 + f, {
      voltage: CUTOFF,
      negative: lerp(before.negative, after.negative),
      positive: lerp(before.positive, after.positive),
    }),
  ];
}

// Skip points closer than 1.5 units, as the static charts do, to keep long discharges light.
function path(points) {
  let d = "",
    last;
  points.forEach((p, i) => {
    const px = x(p.q),
      py = y(p.voltage);
    if (
      !last ||
      i === points.length - 1 ||
      Math.hypot(px - last[0], py - last[1]) > 1.5
    ) {
      d += (d ? "L" : "M") + px.toFixed(1) + " " + py.toFixed(1);
      last = [px, py];
    }
  });
  return d;
}

function explorer(solve) {
  const rate = $("#explorer-rate");
  const clock = $("#explorer-clock");
  const table = $(".rate-setting tbody");
  const electrodes = [...bench.querySelectorAll(".electrode")];
  // Keep the axes from the static plot and reuse the two example runs.
  const svg = $(".explorer-plot svg");
  const examples = new Map([1, 2].map((c) => [c, discharge(solve, c)]));
  const tracker = document.createElementNS(svg.namespaceURI, "g");
  tracker.innerHTML = `<line y1="${TOP}" y2="${H - BOTTOM}"/><circle r="5"/>`;
  tracker.classList.add("tracker");
  svg.append(tracker);
  let points, pending;

  function inspect() {
    const p = points[clock.valueAsNumber];
    tracker.setAttribute("transform", `translate(${x(p.q)} 0)`);
    tracker.querySelector("circle").setAttribute("cy", y(p.voltage));
    const voltage = p.voltage.toFixed(3) + " V";
    $("#explorer-stamp").textContent = minutes(p.t);
    $("#explorer-point").textContent = `${voltage} · ${p.q.toFixed(2)} Ah`;
    clock.setAttribute(
      "aria-valuetext",
      `${minutes(p.t)}, ${voltage}, ${p.q.toFixed(2)} Ah`,
    );
    [p.negative, p.positive].forEach((values, i) =>
      drawElectrode(electrodes[i], values),
    );
  }

  function showSeries(row, style, c, samples) {
    const end = samples.at(-1);
    const cells = table.rows[row].cells;
    cells[0].textContent = `${c}C`;
    cells[1].textContent = c * CAPACITY + " A";
    cells[2].textContent = minutes(end.t);
    cells[3].textContent = end.q.toFixed(2) + " Ah";
    $(`.line.${style}`).setAttribute("d", path(samples));
    $(`.key.${style} + .label`).textContent = `${c}C`;
  }

  function calculate() {
    pending = null;
    // Compare rates at the same delivered charge, starting at half the
    // nominal capacity. Stay at cut-off if the reader selected the end.
    const q = points?.[clock.valueAsNumber].q ?? CAPACITY / 2;
    const atCutoff = points && clock.valueAsNumber === points.length - 1;
    const c = rate.valueAsNumber;
    points = examples.get(c) ?? discharge(solve, c);
    // At 1C show the original comparison in reverse, so there are
    // always two distinct curves and two distinct rows in the table.
    const baseline = c === 1 ? 2 : 1;
    const reference = examples.get(baseline);
    const refEnd = reference.at(-1);
    showSeries(0, "ref", baseline, reference);
    showSeries(1, "a", c, points);
    const end = points.at(-1);
    const current = c * CAPACITY + " A";
    $("#explorer-rate-value").textContent = `${c}C · ${current}`;
    rate.setAttribute("aria-valuetext", `${c}C, ${current}`);
    $("#explorer-share").textContent =
      `${((100 * end.q) / refEnd.q).toFixed(1)}% of the charge delivered at ${baseline}C`;
    // Constant current makes charge proportional to elapsed time. End the
    // scrubber at the last sample, not at the right edge of the plot.
    clock.style.left = (100 * LEFT) / W + "%";
    clock.style.width = (100 * (x(end.q) - LEFT)) / W + "%";
    clock.max = points.length - 1;
    clock.value = atCutoff
      ? clock.max
      : Math.round((q * 3600) / (c * CAPACITY));
    inspect();
  }

  calculate();
  svg.setAttribute("aria-hidden", "true");
  rate.disabled = false;
  bench.querySelectorAll("[hidden]").forEach((el) => (el.hidden = false));
  rate.oninput = () => (pending ??= requestAnimationFrame(calculate));
  clock.oninput = inspect;
  const redraw = () => requestAnimationFrame(inspect);
  new MutationObserver(redraw).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["data-theme"],
  });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", redraw);
}

async function start() {
  const response = await fetch(bench.dataset.model);
  if (!response.ok) throw new Error("Model download failed");
  explorer(await createModel(await response.arrayBuffer()));
}
start().catch((error) =>
  console.warn("PyBaMM browser model unavailable", error),
);
