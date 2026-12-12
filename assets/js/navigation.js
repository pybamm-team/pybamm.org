(() => {
  const nav = document.querySelector("#nav");
  const burger = nav.querySelector(".navbar-burger");
  const toggle = nav.querySelector("#theme-toggle");
  const root = document.documentElement;

  toggle.addEventListener("click", () => {
    const theme = root.dataset.theme === "dark" ? "light" : "dark";
    root.dataset.colorscheme = theme;
    setTheme();
    try { localStorage.setItem("pybamm-theme", theme); } catch {}
  });

  // The theme handles the mobile menu's is-active class.
  burger.addEventListener("click", () => {
    const open = burger.getAttribute("aria-expanded") !== "true";
    burger.setAttribute("aria-expanded", open);
    if (open) nav.querySelector("#navbar-menu a").focus();
  });

  function closeMenus(event) {
    const escape = event.key === "Escape";
    for (const menu of nav.querySelectorAll("details[open]")) {
      if (!escape && menu.contains(event.target)) continue;
      menu.open = false;
      if (escape) {
        menu.querySelector("summary").focus();
        return;
      }
    }
    if ((escape || !nav.contains(event.target)) && burger.classList.contains("is-active")) {
      burger.click();
      if (escape) burger.focus();
    }
  }

  document.addEventListener("click", closeMenus);
  document.addEventListener("focusin", closeMenus);
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") closeMenus(event);
  });
})();
