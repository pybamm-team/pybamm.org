// Send only fixed event names. Keep preview and local interactions out of the totals.
if (location.hostname === "pybamm.org") {
  document.querySelector(".intro .actions .primary")?.addEventListener("click", () => {
    window.plausible?.("Get started");
  });

  const notebooks = document.querySelectorAll(
    'main a[href^="https://colab.research.google.com/"], ' +
    'main a[href^="https://docs.pybamm.org/en/stable/source/examples/notebooks/"]',
  );
  for (const link of notebooks) {
    link.addEventListener("click", () => window.plausible?.("Open notebook"));
  }

  document.querySelector("#ask-panel")?.addEventListener("toggle", (event) => {
    if (event.newState === "open") window.plausible?.("Open Ask PyBaMM");
  });
}
