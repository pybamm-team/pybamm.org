# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["pybamm==26.12.0.0", "numpy"]
# ///
"""Simulate the discharges in the battery modelling guides and draw their figures.

Run `uv run battery_modelling_charts.py` from the download directory, or
`uv run scripts/battery_modelling_charts.py` from the website repository root.
This prints the comparison and writes the SVG charts under assets/figures/.
"""

from html import escape
from pathlib import Path
from timeit import repeat

import numpy as np
import pybamm

FIGURES = Path("assets/figures")
PARAMETERS = "Chen2020"
MODELS = {
    "SPM": pybamm.lithium_ion.SPM,
    "SPMe": pybamm.lithium_ion.SPMe,
    "DFN": pybamm.lithium_ion.DFN,
}


def simulation(model, rate, parameters=PARAMETERS):
    return pybamm.Simulation(
        MODELS[model](),
        parameter_values=pybamm.ParameterValues(parameters),
        C_rate=rate,
        solver=pybamm.IDAKLUSolver(),
    )


def discharge(model, rate, parameters=PARAMETERS):
    """Discharge at a constant C-rate from the parameter set's initial state to the 2.5 V cut-off."""
    sim = simulation(model, rate, parameters)
    # Adaptive output steps: forcing a dense output grid makes IDAKLU fail near electrolyte depletion at 3C.
    sol = sim.solve([0, 1.2 * 3600 / rate])
    # At high rates the reduced model can predict negative concentrations
    # before the voltage event. Only draw the physically meaningful part.
    positive = sol["Positive electrolyte concentration [mol.m-3]"].entries
    end = sol.t[-1]
    depleted = model == "SPMe" and positive.min() < 0
    if depleted:
        end = sol.t[np.flatnonzero(positive.min(axis=0) < 0)[0] - 1]
    t = np.linspace(0, end, 800)
    return {
        "depleted": depleted,
        "t": t / 60,
        "q": sol["Discharge capacity [A.h]"](t=t),
        "v": sol["Voltage [V]"](t=t),
        "termination": sol.termination,
        "c_e positive min": positive.min(),
        "c_e negative min": sol[
            "Negative electrolyte concentration [mol.m-3]"
        ].entries.min(),
    }


def benchmark():
    """Time repeated 1C discharges, excluding the first build and solve."""
    print("\nMedian wall time for 11 calls to Simulation.solve at 1C (IDAKLU)")
    for name in MODELS:
        sim = simulation(name, 1)
        sim.solve([0, 4320])
        times = repeat(lambda sim=sim: sim.solve([0, 4320]), number=1, repeat=11)
        print(f"  {name}: {1000 * np.median(times):.1f} ms")


def difference_mv(run, reference, start, stop):
    """Voltage difference from the reference run, in mV, between two fractions of its run time."""
    t = np.linspace(start, stop, 400) * reference["t"][-1]
    return 1000 * (
        np.interp(t, run["t"], run["v"]) - np.interp(t, reference["t"], reference["v"])
    )


# The live explorer in assets/workbench/explorer.js uses the same frame, so its
# fallback image and the live chart line up.
W, H = 600, 300
LEFT, RIGHT, TOP, BOTTOM = 46, 20, 36, 52


def chart(name, *, title, desc, series, height=H, x_max=5.25):
    pw, ph = W - LEFT - RIGHT, height - TOP - BOTTOM
    y_min, y_max = 2.4, 4.2

    def px(q, v):
        return LEFT + q / x_max * pw, TOP + (y_max - v) / (y_max - y_min) * ph

    # Presentation attributes keep the standalone downloads readable. The
    # website overrides them with the current light or dark theme.
    strokes = {
        "ref": 'stroke="#aab6bf" stroke-width="6"',
        "a": 'stroke="#155982" stroke-width="2.6"',
        "b": 'stroke="#ad4423" stroke-width="2.6" stroke-dasharray="7 4"',
    }
    out = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" '
            f'role="img" aria-labelledby="{name}-title {name}-desc">'
        ),
        f'<title id="{name}-title">{escape(title)}</title>',
        f'<desc id="{name}-desc">{escape(desc)}</desc>',
    ]
    # The cut-off line stands in for a 2.5 V gridline.
    for v in (3.0, 3.5, 4.0):
        _, y = px(0, v)
        out.append(
            f'<line class="grid" stroke="#c7d2d9" x1="{LEFT}" x2="{LEFT + pw}" y1="{y:.1f}" y2="{y:.1f}"/>'
        )
    for v in (2.5, 3.0, 3.5, 4.0):
        _, y = px(0, v)
        out.append(
            f'<text class="tick" x="{LEFT - 8}" y="{y + 4:.1f}" text-anchor="end">{v:.1f}</text>'
        )
    out.append(f'<text class="axis-title" x="{LEFT}" y="{TOP - 15}">Voltage (V)</text>')
    _, base = px(0, y_min)
    out.append(
        f'<line class="axis" stroke="#c7d2d9" x1="{LEFT}" x2="{LEFT + pw}" y1="{base:.1f}" y2="{base:.1f}"/>'
    )
    for q in range(6):
        x, _ = px(q, y_min)
        out.append(
            f'<text class="tick" x="{x:.1f}" y="{base + 20:.1f}" text-anchor="middle">{q}</text>'
        )
    out.append(
        f'<text class="axis-title" x="{LEFT + pw / 2:.1f}" y="{height - 5}" text-anchor="middle">Charge delivered (Ah)</text>'
    )
    _, y = px(0, 2.5)
    out.append(
        f'<line class="cutoff" stroke="#415668" stroke-dasharray="6 4" x1="{LEFT}" x2="{LEFT + pw}" y1="{y:.1f}" y2="{y:.1f}"/>'
    )
    out.append(
        f'<text class="tick" x="{LEFT + 12}" y="{y - 7:.1f}">Cut-off 2.5 V</text>'
    )
    x = 272 if len(series) == 3 else 362
    for s in series:
        y = TOP - 20
        out.append(
            f'<line class="key {s["style"]}" {strokes[s["style"]]} x1="{x}" x2="{x + 20}" y1="{y}" y2="{y}"/>'
        )
        out.append(
            f'<text class="label" x="{x + 27}" y="{y + 4}">{escape(s["name"])}</text>'
        )
        x += 110
    # Reference bands go underneath, so the thinner lines drawn over them stay visible.
    for s in sorted(series, key=lambda s: s["style"] != "ref"):
        points, last = [], None
        for q, v in zip(s["q"], s["v"]):
            p = px(q, v)
            if last is None or np.hypot(p[0] - last[0], p[1] - last[1]) > 1.5:
                points.append(p)
                last = p
        points.append(px(s["q"][-1], s["v"][-1]))
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        out.append(
            f'<path class="line {s["style"]}" {strokes[s["style"]]} fill="none" d="{d}"/>'
        )
    out.append("</svg>")
    (FIGURES / f"{name}.svg").write_text("\n".join(out) + "\n")


def main():
    print(f"PyBaMM {pybamm.__version__}, {PARAMETERS} parameters")
    runs = {(m, r): discharge(m, r) for r in (1, 2, 3) for m in MODELS}

    print(
        "\n| Rate | Model | Time to 2.5 V (min) | Charge delivered (Ah) | Stopped by |"
    )
    for (m, r), run in runs.items():
        if run["depleted"]:
            print(
                f"| {r}C | {m} | — | — | Negative electrolyte concentration before cut-off |"
            )
            continue
        print(
            f"| {r}C | {m} | {run['t'][-1]:.1f} | {run['q'][-1]:.2f} | {run['termination']} |"
        )

    print("\nVoltage difference from the DFN, mV (min, median, max)")
    for r in (1, 2):
        for m in ("SPM", "SPMe"):
            for start, stop in ((0.05, 0.75), (0.05, 0.95)):
                d = difference_mv(runs[(m, r)], runs[("DFN", r)], start, stop)
                print(
                    f"  {r}C {m}, {start:.0%}–{stop:.0%} of DFN run time: {d.min():.0f}, {np.median(d):.0f}, {d.max():.0f}"
                )

    print("\nLowest electrolyte concentration, mol/m3 (starts at 1000)")
    for (m, r), run in runs.items():
        if m != "SPM":
            print(
                f"  {r}C {m}: positive {run['c_e positive min']:.3g}, negative {run['c_e negative min']:.3g}"
            )

    one, two = runs[("SPM", 1)], runs[("SPM", 2)]
    print(
        f"\nSPM 2C vs 1C: {100 * (1 - two['q'][-1] / one['q'][-1]):.1f}% less charge, run time ratio {two['t'][-1] / one['t'][-1]:.3f}"
    )

    FIGURES.mkdir(parents=True, exist_ok=True)
    chart(
        "discharge-rate",
        height=226,
        title="Voltage against charge delivered during a 1C and a 2C discharge",
        desc=(
            f"Single particle model, {PARAMETERS} parameters. At 1C the cell delivers {one['q'][-1]:.2f} Ah in "
            f"{one['t'][-1]:.1f} minutes before reaching the 2.5 V cut-off. At 2C the voltage is lower throughout "
            f"and the cell delivers {two['q'][-1]:.2f} Ah in {two['t'][-1]:.1f} minutes."
        ),
        series=[
            {"name": "1C", "style": "ref", **one},
            {"name": "2C", "style": "a", **two},
        ],
    )
    for r in (1, 2, 3):
        spm, spme, dfn = (runs[(m, r)] for m in MODELS)
        chart(
            f"model-comparison-{r}c",
            title=f"Voltage predicted by the SPM, SPMe and DFN during a {r}C discharge",
            desc=f"{PARAMETERS} parameters. Charge delivered before the 2.5 V cut-off: "
            + ", ".join(
                f"{m} {run['q'][-1]:.2f} Ah"
                if not run["depleted"]
                else f"{m} outside its range of validity"
                for m, run in zip(MODELS, (spm, spme, dfn))
            )
            + ".",
            series=[
                {"name": "DFN", "style": "ref", **dfn},
                {"name": "SPMe", "style": "a", **spme},
                {"name": "SPM", "style": "b", **spm},
            ],
        )
    chen = runs[("DFN", 1)]
    oregan = discharge("DFN", 1, "ORegan2022")
    print(
        f"\n1C DFN with ORegan2022: {oregan['q'][-1]:.2f} Ah, {oregan['termination']}"
    )
    chart(
        "lg-m50-parameters",
        title="Two parameter sets for the LG M50 at 1C",
        desc=(
            f"DFN discharge at 5 A from each set's initial state to 2.5 V. "
            f"Chen2020 delivers {chen['q'][-1]:.2f} Ah and ORegan2022 delivers {oregan['q'][-1]:.2f} Ah."
        ),
        series=[
            {"name": "Chen", "style": "a", **chen},
            {"name": "O’Regan", "style": "b", **oregan},
        ],
    )
    print(f"\nWrote five discharge charts to {FIGURES}")
    benchmark()


if __name__ == "__main__":
    main()
