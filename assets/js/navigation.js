// The theme binds the Pagefind dialog to #search-button.
(() => {
  const nav = document.querySelector(".site-nav");
  const menu = nav.querySelector("#menu-toggle");
  const search = nav.querySelector("#search-button");
  // A local Hugo server may run before Pagefind has built its index.
  if (search && window.PagefindUI) search.hidden = false;
  else search?.remove();
  // A result can point to another section of the current document.
  const dialog = document.querySelector(".search-dialog");
  dialog?.addEventListener("click", (event) => {
    if (event.target.closest("a[href]")) dialog.close();
  });
  menu.hidden = false;
  menu.onclick = () => {
    menu.setAttribute(
      "aria-expanded",
      menu.getAttribute("aria-expanded") !== "true",
    );
  };

  function closeMenus() {
    menu.setAttribute("aria-expanded", "false");
    nav
      .querySelectorAll("details[open]")
      .forEach((item) => (item.open = false));
  }
  document.addEventListener("click", (event) => {
    if (!nav.contains(event.target) || event.target.closest("a,#search-button"))
      closeMenus();
  });
  nav.addEventListener("focusout", (event) => {
    if (event.relatedTarget && !nav.contains(event.relatedTarget)) closeMenus();
  });
  nav.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    const open = nav.querySelector("details[open]");
    if (open) {
      open.open = false;
      open.querySelector("summary").focus();
    } else if (menu.getAttribute("aria-expanded") === "true") {
      closeMenus();
      menu.focus();
    }
  });
})();
