export function ordinaryClick(event) {
  return event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
}

export function screenshot(frame, onReady) {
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
      if (img.parentNode === canvas && img.complete) {
        state(img.naturalWidth ? "ready" : "failed");
        if (img.naturalWidth) onReady?.(img);
      }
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

function imagePoint(img, event) {
  const box = img.getBoundingClientRect();
  const clamp = n => Math.max(0, Math.min(1, n));
  return {x: clamp((event.clientX - box.left) / box.width), y: clamp((event.clientY - box.top) / box.height)};
}

export function imageViewer(dialog) {
  const canvas = dialog.querySelector(".shot-canvas");
  const zoom = dialog.querySelector(".shot-zoom");
  let trigger;
  function sizeFrame(img) {
    if (!zoom) return;
    const w = img?.naturalWidth, h = img?.naturalHeight;
    if (w && h) {
      dialog.style.setProperty("--native-width", w + "px");
      dialog.style.setProperty("--image-ratio", w / h);
    } else {
      dialog.style.removeProperty("--native-width");
      dialog.style.removeProperty("--image-ratio");
    }
  }
  const setZoom = (on, point = {x:.5, y:.5}, cursor) => {
    const img = canvas.querySelector("img");
    if (on && img) {
      const fit = img.getBoundingClientRect().width;
      img.style.width = (img.naturalWidth > fit + 1 ? img.naturalWidth : fit * 2) + "px";
    } else if (img) img.style.removeProperty("width");
    dialog.toggleAttribute("data-actual-size", on);
    zoom?.setAttribute("aria-pressed", String(on));
    if (!on) { canvas.scrollTo(0, 0); return; }
    const image = canvas.querySelector("img").getBoundingClientRect();
    const frame = canvas.getBoundingClientRect();
    // Keep the same image pixel under the pointer when switching from fit to detail.
    canvas.scrollLeft += image.left + point.x * image.width - (cursor?.clientX ?? frame.left + canvas.clientWidth / 2);
    canvas.scrollTop += image.top + point.y * image.height - (cursor?.clientY ?? frame.top + canvas.clientHeight / 2);
  };
  const viewer = screenshot(dialog.querySelector(".shot-frame"), sizeFrame);
  if (zoom) {
    const toggle = (point, cursor) => { if (canvas.querySelector("img")?.naturalWidth) setZoom(!dialog.hasAttribute("data-actual-size"), point, cursor); };
    zoom.addEventListener("click", () => toggle());
    canvas.addEventListener("click", event => { if (event.target.tagName === "IMG") toggle(imagePoint(event.target, event), event); });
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
  return (link, caption, url = link.href) => {
    trigger = link;
    setZoom(false);
    sizeFrame(link.matches("img") ? link : link.querySelector("img"));
    dialog.querySelector(".shot-original").href = url;
    dialog.querySelector("#shot-title").textContent = caption;
    dialog.showModal();
    viewer.show(url, caption);
  };
}
