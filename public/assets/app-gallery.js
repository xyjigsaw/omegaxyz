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
function ordinaryClick(event) {
  return event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
}

function screenshot(frame) {
  const canvas = frame.querySelector(".exhibit-screen, .shot-canvas");
  const status = frame.querySelector('[role="status"]');
  const retry = frame.querySelector(".shot-retry");
  function state(value) {
    if (frame.dataset.state === value) return;
    frame.dataset.state = value;
    canvas.setAttribute("aria-busy", String(value === "pending"));
    status.textContent = status.dataset[value] || "";
    retry.hidden = value !== "failed";
  }
  function watch(img) {
    const settle = () => {
      // Ignore completions from a previously selected or dismissed screenshot.
      if (img.parentNode === canvas && img.complete) state(img.naturalWidth ? "ready" : "failed");
    };
    img.onload = img.onerror = settle;
    if (img.complete) settle(); else state("pending");
  }
  function show(src, alt) {
    const img = new Image();
    img.alt = alt;
    img.decoding = "async";
    img.src = src;
    canvas.replaceChildren(img);
    watch(img);
  }
  retry.addEventListener("click", () => {
    const img = canvas.querySelector("img");
    if (img) {
      (frame.closest("dialog")?.querySelector(".shot-close") || canvas).focus({preventScroll: true});
      show(img.src, img.alt);
    }
  });
  if (canvas.firstElementChild) watch(canvas.firstElementChild);
  return {show, clear() { canvas.replaceChildren(); state("idle"); }};
}

const dialog = document.querySelector(".shot-dialog");
const viewer = screenshot(dialog.querySelector(".shot-frame"));
const original = dialog.querySelector(".shot-original");
dialog.querySelector(".shot-close").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", event => {
  if (event.target !== dialog) return;
  const r = dialog.getBoundingClientRect();
  if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
});
dialog.addEventListener("close", () => { if (!dialog.open) viewer.clear(); });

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
    original.href = screen.href;
    dialog.querySelector("#shot-title").textContent = caption.textContent;
    dialog.showModal();
    viewer.show(screen.href, caption.textContent);
  });
}
