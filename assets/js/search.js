const dialog = document.querySelector(".search-dialog");
const button = document.querySelector("#search-button");

if (dialog && button) {
  const mac = /Mac|iPhone|iPad|iPod/.test(navigator.platform);
  button.title = mac ? "Search (⌘K)" : "Search (Ctrl+K)";
  button.hidden = false;

  // Pagefind's UI and index are only needed once a visitor opens search.
  function loadSearch() {
    const base = new URL(dialog.dataset.index, document.baseURI);
    const css = document.createElement("link");
    css.rel = "stylesheet";
    css.href = new URL("pagefind-ui.css", base);
    const script = document.createElement("script");
    script.src = new URL("pagefind-ui.js", base);
    const host = dialog.querySelector("#site-search");
    const status = host.querySelector("[role=status]");
    status.textContent = "Loading search…";
    function failed() {
      status.textContent = "Search could not load. Close and reopen to try again.";
      css.remove();
      script.remove();
      loaded = false;
    }
    script.onerror = failed;
    script.onload = async () => {
      // PagefindUI uses this same module. Wait for the index before accepting a query.
      let index;
      try {
        index = await import(new URL("pagefind.js", base).href);
        await index.filters();
      } catch {
        await index?.destroy();
        failed();
        return;
      }
      host.replaceChildren();
      new window.PagefindUI({
        element: host,
        bundlePath: base.pathname,
        resetStyles: false,
        showSubResults: true,
        showImages: false,
      });
      if (dialog.open) host.querySelector("input")?.focus();
    };
    document.head.append(css, script);
  }

  let loaded = false;
  function openSearch() {
    dialog.showModal();
    if (!loaded) {
      loaded = true;
      loadSearch();
    }
    dialog.querySelector("input")?.focus();
  }

  button.addEventListener("click", openSearch);
  dialog.addEventListener("click", (event) => {
    if (event.target.closest("a[href]")) dialog.close();
    if (event.target !== dialog) return;
    const { left, right, top, bottom } = dialog.getBoundingClientRect();
    const { clientX: x, clientY: y } = event;
    if (x < left || x > right || y < top || y > bottom) dialog.close();
  });
  document.addEventListener("keydown", (event) => {
    if (!(mac ? event.metaKey : event.ctrlKey) || event.key !== "k") return;
    if (document.querySelector("dialog[open]:not(.search-dialog)")) return;
    event.preventDefault();
    if (dialog.open) dialog.close();
    else openSearch();
  });
}
