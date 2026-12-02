import {ordinaryClick, screenshot, imageViewer} from "./image-viewer.js?v=3";

const alternate = document.querySelector(".nav-lang");
if (alternate) {
  const syncLanguage = () => {
    const url = new URL(alternate.href);
    url.hash = document.getElementById(location.hash.slice(1))?.matches(".exhibit-work") ? location.hash : "";
    alternate.href = url.href;
  };
  syncLanguage();
  window.addEventListener("hashchange", syncLanguage);
}
const dialog = document.querySelector(".shot-dialog");
const openImage = imageViewer(dialog);

for (const view of document.querySelectorAll(".exhibit-view")) {
  const preview = screenshot(view.querySelector(".shot-frame"));
  const screen = view.querySelector(".exhibit-screen");
  const caption = view.querySelector(".exhibit-caption");
  const controls = view.querySelector(".exhibit-switch");
  controls.addEventListener("click", event => {
    const link = event.target.closest("a[data-src]");
    if (!link || !ordinaryClick(event)) return;
    event.preventDefault();
    if (link.hasAttribute("aria-current")) return;
    controls.querySelector("[aria-current]")?.removeAttribute("aria-current");
    link.setAttribute("aria-current", "true");
    caption.textContent = link.dataset.alt;
    screen.href = link.href;
    preview.show(link.dataset.src, link.dataset.alt);
  });
  screen.addEventListener("click", event => {
    if (!ordinaryClick(event) || typeof dialog.showModal !== "function") return;
    event.preventDefault();
    openImage(screen, caption.textContent);
  });
}
