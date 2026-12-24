/**
 * Planet simulator: page elements shared by several renderers and the notice banner (showNotice).
 */

export const catalogEl = document.querySelector("#planet-catalog");
export const districtsCatalogEl = document.querySelector("#planet-districts-catalog");

const noticeEl = document.querySelector("#planet-sim-notice");
let noticeTimer = null;
// T5614: notices given by the same change (traditions, policies and edicts dropped together) are shown one after another.
let noticeSameTask = false;
export function showNotice(text) {
  if (!noticeEl) return;
  noticeEl.textContent = noticeSameTask && !noticeEl.hidden && noticeEl.textContent ? `${noticeEl.textContent} ${text}` : text;
  noticeSameTask = true;
  queueMicrotask(() => { noticeSameTask = false; });
  noticeEl.hidden = false;
  clearTimeout(noticeTimer);
  noticeTimer = setTimeout(() => { noticeEl.hidden = true; }, 10000);
}
