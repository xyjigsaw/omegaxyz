const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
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
for (const view of document.querySelectorAll(".exhibit-view")) {
  const image = view.querySelector("img");
  const caption = view.querySelector(".exhibit-caption");
  const controls = view.querySelector(".exhibit-switch");
  controls.addEventListener("click", event => {
    const link = event.target.closest("a[data-src]");
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (link.hasAttribute("aria-current")) return;
    controls.querySelector("[aria-current]")?.removeAttribute("aria-current");
    link.setAttribute("aria-current", "true");
    image.alt = caption.textContent = link.dataset.alt;
    image.loading = "eager";
    image.src = link.dataset.src;
    view.querySelector(".exhibit-screen").href = link.href;
  });
  image.addEventListener("load", () => {
    if (!reducedMotion.matches) image.animate([{opacity: .65}, {opacity: 1}], {duration: 200});
  });
}
