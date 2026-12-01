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
  controls.hidden = false;
  controls.addEventListener("click", event => {
    const button = event.target.closest("button[data-src]");
    if (!button || button.getAttribute("aria-pressed") === "true") return;
    for (const item of controls.querySelectorAll("button")) {
      item.setAttribute("aria-pressed", String(item === button));
    }
    image.alt = caption.textContent = button.dataset.alt;
    image.loading = "eager";
    image.src = button.dataset.src;
    view.querySelector(".exhibit-screen").href = button.dataset.full || button.dataset.src;
  });
  image.addEventListener("load", () => {
    if (!reducedMotion.matches) image.animate([{opacity: .65}, {opacity: 1}], {duration: 200});
  });
}
