import { loadModel, discharge } from "./model.mjs";

const demo = document.querySelector(".demo");
const find = selector => demo.querySelector(selector);
const area = find(".plot-area");
const cursor = find(".plot-area input");
const compare = find(".rate input");
const rateButtons = demo.querySelectorAll(".rate button");
const views = demo.querySelectorAll(".views button");
const examples = demo.querySelectorAll("#python pre");
const legends = demo.querySelectorAll(".legend > span");
const markers = demo.querySelectorAll(".inspection span");
const status = find('[role="status"]');
let runs = [];
let minutes;

function x(time) { return time / (minutes * 60) * 100; }
function y(voltage) { return (4.5 - voltage) / 2 * 100; }

function inspect() {
  // Samples are one second apart except for the interpolated cut-off.
  // Stop each readout independently when the shared cursor passes it.
  const index = cursor.valueAsNumber;
  const time = Math.min(index, Math.max(...runs.map(run => run.end)));
  const terminal = run => time <= run.end ? run.samples[index][1] : null;
  const [first, second] = runs;
  const voltages = [terminal(first), second ? terminal(second) : first.samples[index][2]];
  const readouts = [Math.round(time) + " seconds"];
  const positions = [];
  voltages.forEach((voltage, i) => {
    const text = voltage === null ? "Ended" : voltage.toFixed(2) + " V";
    legends[i].querySelector("b").textContent = text;
    const name = second ? runs[i].rate + "C terminal" : (i === 0 ? "terminal" : "open circuit");
    readouts.push(name + " " + text);
    markers[i].hidden = voltage === null;
    if (voltage !== null) {
      markers[i].style.top = y(voltage) + "%";
      positions.push(y(voltage));
    }
  });
  cursor.setAttribute("aria-valuetext", readouts.join(", "));
  const label = find("output");
  label.textContent = (time / 60).toFixed(1) + " min";
  area.style.setProperty("--time", x(time) + "%");
  area.style.setProperty("--upper", Math.min(...positions) + "%");
  area.style.setProperty("--lower", Math.max(...positions) + "%");
  label.classList.toggle("below", Math.min(...positions) < 24);
}

function drawAxis(last) {
  // Fit the full discharge with four to six evenly spaced time intervals.
  const interval = [5, 10, 15, 25].find(step => last <= step * 6 * 60);
  const count = Math.ceil(last / (60 * interval));
  minutes = count * interval;
  area.style.setProperty("--columns", count);
  const ticks = find(".ticks-x");
  ticks.replaceChildren();
  for (let i = 0; i <= count; i++) {
    const tick = document.createElement("span");
    tick.textContent = i * interval;
    ticks.append(tick);
  }
}

function path(samples, column) {
  // Keep the full series for inspection/export. Thin only the drawn line.
  const stride = Math.ceil(samples.length / 500);
  const points = samples.filter((_, i) => i % stride === 0 || i === samples.length - 1);
  return "M" + points.map(row =>
    x(row[0]).toFixed(3) + "," + y(row[column]).toFixed(3)
  ).join(" ");
}

function plot(model, rates) {
  runs = rates.map(rate => {
    const existing = runs.find(run => run.rate === rate);
    if (existing) return existing;
    const samples = discharge(model, rate);
    return { rate, samples, end: samples.at(-1)[0] };
  });
  const [first, second] = runs;
  const ends = runs.map(run => run.end);
  drawAxis(Math.max(...ends));
  const line = path(first.samples, 1);
  find(".curve").setAttribute("d", line);
  find(".plot-area .secondary").setAttribute("d", second ? path(second.samples, 1) : path(first.samples, 2));
  find(".area").setAttribute("d", line + " L0 100 Z");
  legends[0].firstElementChild.textContent = second ? first.rate + "C" : "Terminal";
  legends[1].firstElementChild.textContent = second ? second.rate + "C" : "Open circuit";
  const fraction = cursor.max ? cursor.valueAsNumber / Number(cursor.max) : 0.62;
  cursor.max = Math.ceil(Math.max(...ends));
  // Start comparisons where both curves still have voltage readings.
  cursor.value = Math.round((second ? 0.62 : fraction) * Math.min(...ends));
  inspect();

  compare.checked = Boolean(second);
  for (const button of rateButtons) {
    button.setAttribute("aria-pressed", rates.includes(Number(button.value)));
    button.classList.toggle("secondary", Number(button.value) === second?.rate);
  }
  examples[0].hidden = Boolean(second);
  examples[1].hidden = !second;
  find("#python pre:not([hidden]) strong").textContent = rates.join(", ");
  status.classList.toggle("visually-hidden", !second);
  status.textContent = "Time to 2.5 V  ·  " + runs.map(run =>
    run.rate + "C in " + (run.end / 60).toFixed(1) + " min"
  ).join("  ·  ");
}

function download() {
  const prefix = rate => runs.length === 2 ? rate + "," : "";
  const header = prefix("C-rate") + "Time [s],Voltage [V],Bulk open-circuit voltage [V]";
  const rows = runs.flatMap(({rate, samples}) => samples.map(([t, v, ocv]) =>
    prefix(rate) + [t.toFixed(3), v.toFixed(6), ocv.toFixed(6)].join(",")
  ));
  const csv = new Blob([header + "\n", rows.join("\n")], {type: "text/csv"});
  const link = document.createElement("a");
  link.href = URL.createObjectURL(csv);
  link.download = "SPM-Chen2020-" + runs.map(run => run.rate + "C").join("-") + ".csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

function start(model) {
  compare.addEventListener("change", () => {
    const rate = runs[0].rate;
    plot(model, compare.checked ? [rate, rate === 1 ? 2 : 1] : [rate]);
  });
  for (const button of rateButtons) {
    button.addEventListener("click", () => {
      const rate = Number(button.value);
      const [first, second] = runs;
      if (!second) plot(model, [rate]);
      else if (rate === first.rate) plot(model, [second.rate]);
      else if (rate === second.rate) plot(model, [first.rate]);
      else plot(model, [first.rate, rate]);
    });
  }
  for (const button of views) {
    button.addEventListener("click", () => {
      for (const view of views) {
        view.setAttribute("aria-pressed", view === button);
        document.getElementById(view.getAttribute("aria-controls")).hidden = view !== button;
      }
    });
  }
  cursor.addEventListener("input", inspect);
  // The axis can extend past the last sample. Use plot coordinates for
  // pointers, and the native range for keyboard and assistive technology.
  function inspectPointer(event) {
    const bounds = area.getBoundingClientRect();
    const fraction = (event.clientX - bounds.left) / bounds.width;
    cursor.value = Math.round(fraction * minutes * 60);
    inspect();
  }
  area.addEventListener("pointermove", inspectPointer);
  area.addEventListener("pointerdown", event => {
    cursor.focus({preventScroll: true});
    inspectPointer(event);
  });
  find(".csv").addEventListener("click", download);

  plot(model, [Number(find('.rate [aria-pressed="true"]').value)]);
  find("#python").hidden = true;
  for (const element of demo.querySelectorAll("#plot, .views, .rate, .csv")) element.hidden = false;
}

const copy = find(".code-actions button");
copy.hidden = false;
copy.addEventListener("click", async () => {
  const code = find("#python pre:not([hidden])");
  try {
    await navigator.clipboard.writeText(code.textContent);
    copy.textContent = "Copied";
  } catch {
    window.getSelection().selectAllChildren(code);
    copy.textContent = "Code selected";
  }
  setTimeout(() => { copy.textContent = "Copy code"; }, 2000);
});

try {
  const response = await fetch(demo.dataset.model);
  start(await loadModel(await response.arrayBuffer()));
} catch (error) {
  console.warn("PyBaMM browser model unavailable", error);
  status.classList.remove("visually-hidden");
  status.textContent = "The live plot is unavailable. Run the example above in Python.";
}
