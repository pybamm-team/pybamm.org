// Keep a working YouTube link on browsers without modal dialogs and on modified clicks.
const player = document.getElementById("recording-player");
if (player.showModal) {
  const frame = player.querySelector(".player-frame");
  for (const link of document.querySelectorAll(".recording")) {
    link.addEventListener("click", (event) => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const template = link.closest("article").querySelector("template");
      player.querySelector("#player-title").textContent = link.querySelector(".recording-title").textContent;
      player.querySelector("a").href = link.href;
      player.showModal();
      frame.replaceChildren(template.content.cloneNode(true));
    });
  }
  player.addEventListener("close", () => frame.replaceChildren());
  player.addEventListener("click", (event) => {
    if (event.target !== player) return;
    const bounds = player.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) player.close();
  });
}
