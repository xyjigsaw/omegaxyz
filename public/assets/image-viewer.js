export function ordinaryClick(event) {
  return event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
}

export function screenshot(frame) {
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

export function imageViewer(dialog) {
  const viewer = screenshot(dialog.querySelector(".shot-frame"));
  const canvas = dialog.querySelector(".shot-canvas");
  const zoom = dialog.querySelector(".shot-zoom");
  let trigger;
  const setZoom = on => {
    dialog.toggleAttribute("data-actual-size", on);
    zoom?.setAttribute("aria-pressed", String(on));
    canvas.scrollTo(0, 0);
  };
  if (zoom) {
    const toggle = () => { if (canvas.querySelector("img")?.naturalWidth) setZoom(!dialog.hasAttribute("data-actual-size")); };
    zoom.addEventListener("click", toggle);
    canvas.addEventListener("click", event => { if (event.target.tagName === "IMG") toggle(); });
  }
  dialog.querySelector(".shot-close").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
  dialog.addEventListener("close", () => {
    if (dialog.open) return;
    viewer.clear();
    setZoom(false);
    trigger?.focus({preventScroll: true});
  });
  return (link, caption) => {
    trigger = link;
    dialog.querySelector(".shot-original").href = link.href;
    dialog.querySelector("#shot-title").textContent = caption;
    dialog.showModal();
    viewer.show(link.href, caption);
  };
}
