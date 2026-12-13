import { createModel, profiles, experiment, csv } from "./model.mjs";
import { drawParticle } from "./particles.js";

const home = document.querySelector("main.home");
const $ = (selector) => home.querySelector(selector);
const clamp = (n, a, b) => Math.max(a, Math.min(b, n));

function copyButton(button, source) {
  const label = button.textContent;
  button.hidden = false;
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(source.textContent);
      button.textContent = "Copied";
    } catch {
      window.getSelection().selectAllChildren(source);
      button.textContent = "Selected";
    }
    setTimeout(() => (button.textContent = label), 1500);
  };
}

function download(text) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type: "text/csv" }));
  a.download = "SPM-Chen2020-profile.csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}

function editor(bars, rates, onChange) {
  const sliders = rates.map((_, i) => {
    const bar = document.createElement("button");
    bar.type = "button";
    bar.setAttribute("role", "slider");
    bar.setAttribute("aria-label", `Minute ${i + 1}, discharge rate`);
    bar.setAttribute("aria-orientation", "vertical");
    bar.setAttribute("aria-valuemin", "0");
    bar.setAttribute("aria-valuemax", "2.5");
    bar.tabIndex = i === 0 ? 0 : -1;
    bar.onfocus = () => {
      sliders.forEach((other) => (other.tabIndex = other === bar ? 0 : -1));
      if (!bars.matches(":active")) onChange(i, false);
    };
    bar.onkeydown = (e) => {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        sliders[
          clamp(i + (e.key === "ArrowRight" ? 1 : -1), 0, rates.length - 1)
        ].focus();
        return;
      }
      const next = {
        ArrowDown: rates[i] - 0.25,
        ArrowUp: rates[i] + 0.25,
        Home: 0,
        End: 2.5,
      };
      if (Object.hasOwn(next, e.key)) {
        e.preventDefault();
        rates[i] = clamp(next[e.key], 0, 2.5);
        onChange(i);
      }
    };
    bars.append(bar);
    return bar;
  });
  let last;
  function paint(e) {
    const box = bars.getBoundingClientRect();
    const i = clamp(
      Math.floor((rates.length * (e.clientX - box.left)) / box.width),
      0,
      rates.length - 1,
    );
    const rate = clamp(
      Math.round((10 * (box.bottom - e.clientY)) / box.height) / 4,
      0,
      2.5,
    );
    // Interpolate skipped columns during a fast drag, preserving the previous bar.
    if (last !== undefined && last !== i) {
      const step = Math.sign(i - last);
      for (let j = last + step; j !== i; j += step) {
        rates[j] =
          Math.round(
            4 *
              (rates[last] + ((rate - rates[last]) * (j - last)) / (i - last)),
          ) / 4;
      }
    }
    rates[i] = rate;
    last = i;
    onChange(i);
  }
  bars.onpointerdown = (e) => {
    if (!e.isPrimary || e.button !== 0) return;
    bars.setPointerCapture(e.pointerId);
    last = undefined;
    paint(e);
  };
  bars.onpointermove = (e) => {
    if (bars.hasPointerCapture(e.pointerId)) paint(e);
  };
  return () =>
    sliders.forEach((bar, i) => {
      bar.style.setProperty("--high", rates[i] * 40 + "%");
      bar.setAttribute("aria-valuenow", rates[i]);
      bar.setAttribute("aria-valuetext", rates[i] + "C");
      bar.title = "Minute " + (i + 1) + " · " + rates[i] + "C";
    });
}

function workbench(solve) {
  const clock = $("#clock"),
    bars = $("#load"),
    preset = $("#preset"),
    boost = $("#boost"),
    play = $("#play");
  const rates = [...profiles.rest];
  const x = (t) => 35 + (530 * t) / clock.max;
  const y = (v) => 10 + (4.2 - v) * 69;
  const electrodes = [...home.querySelectorAll(".electrode")];
  let readings, animation, update;

  $("#scope .grid").innerHTML =
    [3, 3.5, 4]
      .map(
        (v) =>
          `<path d="M35 ${y(v)}H565"/><text x="25" y="${y(v) + 4}" text-anchor="end">${v.toFixed(1)}</text>`,
      )
      .join("") +
    [0, 5, 10, 15, 20]
      .map(
        (m) =>
          `<text x="${x(m * 60)}" y="114" text-anchor="${m === 20 ? "end" : "middle"}">${m}${m === 20 ? " min" : ""}</text>`,
      )
      .join("");

  function inspect() {
    const t = clock.valueAsNumber;
    const { rate, voltage, negative, positive } = readings[t];
    const index = Math.min(rates.length - 1, Math.floor(t / 60));
    $("#stamp").textContent =
      Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0");
    bars.querySelector(".here")?.classList.remove("here");
    bars.children[index].classList.add("here");
    $("#setting-value").textContent = bars.children[index].title;
    $("#phase").textContent = rate ? rate + "C discharge" : "Rest";
    $("#volt").textContent = voltage.toFixed(3) + " V";
    clock.setAttribute(
      "aria-valuetext",
      `${t} seconds, ${$("#phase").textContent}, ${$("#volt").textContent}`,
    );
    $("#tracker").setAttribute("transform", `translate(${x(t)} 0)`);
    $("#tracker circle").setAttribute("cy", y(voltage));
    [negative, positive].forEach((values, i) => {
      const electrode = electrodes[i];
      drawParticle(electrode.querySelector("canvas"), values, boost.checked);
      const [inner, surface] = electrode.querySelectorAll(".values span");
      inner.textContent = "Inner " + (values[0] * 100).toFixed(1) + "%";
      surface.textContent = "Surface " + (values.at(-1) * 100).toFixed(1) + "%";
    });
  }

  function calculate() {
    update = null;
    refreshBars();
    readings = solve(rates);
    const points = readings.map(
      ({ voltage }, i) => x(i).toFixed(2) + " " + y(voltage).toFixed(2),
    );
    $("#scope .trace").setAttribute("d", "M" + points.join("L"));
    inspect();
  }

  function stop() {
    cancelAnimationFrame(animation);
    animation = null;
    play.textContent = "Play";
  }
  play.onclick = () => {
    if (animation) return stop();
    const start = performance.now(),
      initial = clock.value === clock.max ? 0 : clock.valueAsNumber;
    play.textContent = "Pause";
    function advance(now) {
      const t = initial + Math.floor((now - start) * 0.03);
      if (clock.valueAsNumber !== t) {
        clock.value = t;
        inspect();
      }
      if (t < clock.max) animation = requestAnimationFrame(advance);
      else stop();
    }
    animation = requestAnimationFrame(advance);
  };
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stop();
  });
  clock.oninput = () => {
    stop();
    inspect();
  };
  boost.onchange = inspect;
  window
    .matchMedia("(prefers-color-scheme: dark)")
    .addEventListener("change", () => requestAnimationFrame(inspect));

  const refreshBars = editor(bars, rates, (i, edited = true) => {
    stop();
    if (edited) preset.value = "custom";
    clock.value = (i + 1) * 60 - 1;
    if (edited) update ??= requestAnimationFrame(calculate);
    else inspect();
  });
  preset.onchange = () => {
    stop();
    cancelAnimationFrame(update);
    rates.splice(0, rates.length, ...profiles[preset.value]);
    clock.value = 599;
    calculate();
  };
  $("#show-model").onclick = () => {
    stop();
    $("#experiment").textContent = experiment(rates);
    $("#model-info").showModal();
  };
  $("#csv").onclick = () => {
    if (update) {
      cancelAnimationFrame(update);
      calculate();
    }
    download(csv(readings));
  };
  copyButton($("#copy-code"), $("#experiment"));
  preset.value = "rest";
  preset.onchange();
  $("#fallback").hidden = true;
  $(".protocol").hidden = false;
  $(".lab").hidden = false;
}

copyButton($("#copy-install"), $(".install code"));
async function start() {
  const response = await fetch($(".bench").dataset.model);
  if (!response.ok) throw new Error("Model download failed");
  workbench(await createModel(await response.arrayBuffer()));
}
start().catch((error) =>
  console.warn("PyBaMM browser model unavailable", error),
);
