import {ordinaryClick, imagePoint, imageViewer} from "./image-viewer.js?v=2";

const content = document.querySelector("[data-post-reader] .article-content");
const dialog = document.querySelector(".shot-dialog");
if (content && typeof dialog?.showModal === "function") {
  const openImage = imageViewer(dialog);
  const extension = /\.(?:avif|gif|jpe?g|png|svg|webp)$/i;
  const urlOf = value => { try { return new URL(value); } catch { return null; } };
  const originals = new Map();
  for (const link of content.querySelectorAll("a[href]:not([download])")) {
    const images = link.querySelectorAll("img[src]");
    if (images.length !== 1 || link.textContent.trim() || link.hasAttribute("onclick")) continue;
    const img = images[0];
    const target = urlOf(link.href);
    if (!target || !/^https?:$/.test(target.protocol) || !extension.test(target.pathname) ||
        target.hash || target.searchParams.has("download") || target.searchParams.has("attachment") ||
        /attachment/i.test(target.searchParams.get("response-content-disposition") || "")) continue;
    // WordPress often links photo-300x200.jpg to photo.jpg. Never capture an unrelated destination.
    const matches = [img.src, img.currentSrc].some(src => {
      if (!src) return false;
      const preview = urlOf(src);
      return preview?.origin === target.origin && (preview.pathname === target.pathname ||
        preview.pathname.replace(/-\d+x\d+(?=\.[^.]+$)/, "") === target.pathname);
    });
    if (matches) {
      originals.set(link, img);
      link.setAttribute("aria-haspopup", "dialog");
    }
  }
  // Do not wrap figures or change article layout, and never take over other native controls.
  const standalone = new Set();
  for (const img of content.querySelectorAll("img[src]")) {
    if (img.closest("a,button,label,summary,[role=button],[role=link],[onclick],[tabindex],[aria-hidden=true],.katex,pre,code") ||
        img.matches("[usemap],.emoji,.wp-smiley,[role=presentation],[role=none],.ql-img-inline-formula,.ql-img-displayed-equation") ||
        !/^https?:$/.test(urlOf(img.currentSrc || img.src)?.protocol)) continue;
    if (["width","height"].some(attr => { const n = Number(img.getAttribute(attr)); return n > 0 && n <= 24; })) continue;
    img.tabIndex = 0;
    img.setAttribute("role", "button");
    img.setAttribute("aria-haspopup", "dialog");
    img.setAttribute("aria-label", (document.documentElement.lang === "en" ? "Enlarge image" : "放大图片") +
      (img.alt ? ": " + img.alt : ""));
    standalone.add(img);
  }
  function open(event, trigger, img, pointer) {
    event.preventDefault();
    const caption = img.alt.trim() || img.closest("figure")?.querySelector("figcaption")?.textContent.trim();
    const url = trigger === img ? (img.currentSrc || img.src) : trigger.href;
    openImage(trigger, caption || (document.documentElement.lang === "en" ? "Image" : "图片"), url,
      pointer ? imagePoint(img, event) : null);
  }
  content.addEventListener("click", event => {
    if (event.defaultPrevented || !ordinaryClick(event)) return;
    const trigger = standalone.has(event.target) ? event.target : event.target.closest("a");
    const img = standalone.has(trigger) ? trigger : originals.get(trigger);
    if (img) open(event, trigger, img, event.detail > 0);
  });
  content.addEventListener("keydown", event => {
    if (!event.repeat && ["Enter"," "].includes(event.key) && standalone.has(event.target)) open(event, event.target, event.target, false);
  });
}
