// Include headings from HTML shortcodes
// (teams and release notes) as well as headings rendered from Markdown.
function setupShortcuts() {
  const nav = document.querySelector(".page-contents");
  if (!nav) return;
  const depth = Number(nav.dataset.depth);
  const headings = Array.from(
    document.querySelectorAll(".content-container > :is(h2,h3,h4)[id]"),
  ).filter((heading) => Number(heading.tagName[1]) <= depth + 1);
  if (headings.length < 2) return;

  const details = nav.querySelector("details");
  const links = headings.map((heading) => {
    const link = document.createElement("a");
    link.href = "#" + encodeURIComponent(heading.id);
    link.textContent = heading.textContent.trim();
    link.dataset.level = heading.tagName;
    details.append(link);
    return link;
  });

  const desktop = window.matchMedia("(min-width: 1001px)");
  const onResize = () => (details.open = desktop.matches);
  desktop.addEventListener("change", onResize);
  onResize();
  nav.hidden = false;

  let current;
  function highlight() {
    if (!details.open) return;
    const top = document.querySelector(".site-nav").offsetHeight + 40;
    const index = headings.findLastIndex(
      (h) => h.getBoundingClientRect().top <= top,
    );
    if (links[index] === current) return;
    current?.removeAttribute("aria-current");
    current = links[index];
    current?.setAttribute("aria-current", "location");
  }
  window.addEventListener("scroll", highlight, { passive: true });
  details.addEventListener("toggle", highlight);
  highlight();
}

setupShortcuts();
