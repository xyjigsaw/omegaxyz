import {ordinaryClick, imageViewer} from "./image-viewer.js?v=1";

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
  content.addEventListener("click", event => {
    if (event.defaultPrevented || !ordinaryClick(event)) return;
    const link = event.target.closest("a");
    const img = originals.get(link);
    if (!img) return;
    event.preventDefault();
    const caption = img.alt.trim() || img.closest("figure")?.querySelector("figcaption")?.textContent.trim();
    openImage(link, caption || (document.documentElement.lang === "en" ? "Image" : "图片"));
  });
}
