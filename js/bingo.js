/**
 * Stellaris bingos (bingo.html), generic engine (P24.1).
 *
 * Every bingo is one entry of BINGOS (js/bingo-data.js): the selector lists them all and the
 * board is built from the entry's layout ("grid", "ordered" or "shape"), icon size and items.
 * Each cell is a button: greyscale by default, in colour once clicked (click again to unmark).
 * The marks of each bingo are kept in localStorage (one key per bingo id, T5401), so they survive
 * reloads; the clear button unmarks every cell of the visible bingo.
 *
 * The download button draws a PNG of the visible bingo with its current marks: "grid" and
 * "ordered" bingos in a fixed number of columns (layout.columns), "shape" bingos with their
 * own cell positions, whatever the screen width. A bingo may set the icon size of its PNG and
 * leave the names out of it (png in js/bingo-data.js).
 *
 * The language and the translations of the static markup (data-i18n / data-i18n-attr) are
 * handled by the shared shell (js/page-shell.js); this module only repaints the bingo.
 */

import { t } from "./i18n.js";
import "./i18n-bingo.js";
import "./i18n-bingo-game.js";
import "./i18n-empire-names.js";
import { getLang, applyPageTranslations, onLanguageChange } from "./page-shell.js";
import { STELLARIS_ASSETS_BASE as IMAGE_BASE } from "./asset-config.js";
import { BINGOS } from "./bingo-data.js";

const DEFAULT_COLUMNS = 9;
/** Icon size of a PNG cell, in logical pixels, when the bingo does not set its own (png.cellImage). */
const DEFAULT_PNG_IMAGE = 130;

const typeSelect = document.querySelector("#bingo-type");
const descriptionEl = document.querySelector("#bingo-description");
const grid = document.querySelector("#bingo-grid");
const emptyMessage = document.querySelector("#bingo-empty");
const downloadButton = document.querySelector("#bingo-download");
const downloadStatus = document.querySelector("#bingo-download-status");
const clearButton = document.querySelector("#bingo-clear");

/** localStorage key of a bingo's marks: a JSON array of the ids of its marked cells. */
const STORAGE_PREFIX = "codex-ignis-bingo-";

let currentLang = getLang();
let currentBingo = BINGOS[0];
// Marked cells per bingo id (Set of item ids), read from localStorage the first time a bingo is shown.
const markedState = new Map();

/** Identity of an item inside its bingo: its `id`, or its i18n key when it has none. */
const itemId = (item) => item.id ?? item.i18nKey;

/** Name of an item: its i18n text, its detail after a dash and its variant in brackets, when it has them. */
function itemName(item) {
    const base = t(currentLang, item.i18nKey);
    const name = item.detailKey ? `${base} – ${t(currentLang, item.detailKey)}` : base;
    return item.variantKey ? `${name} (${t(currentLang, item.variantKey)})` : name;
}

/** Marked item ids of a bingo, loaded from localStorage once (an unreadable value counts as empty). */
function marksOf(bingo) {
    let marks = markedState.get(bingo.id);
    if (marks) return marks;
    marks = new Set();
    try {
        const stored = JSON.parse(localStorage.getItem(STORAGE_PREFIX + bingo.id) || "[]");
        if (Array.isArray(stored)) stored.forEach((id) => typeof id === "string" && marks.add(id));
    } catch {
        // Storage blocked or a broken value: start with no marks.
    }
    markedState.set(bingo.id, marks);
    return marks;
}

/** Writes a bingo's marks to localStorage (the key is removed when no cell is marked). */
function saveMarks(bingo) {
    const marks = marksOf(bingo);
    try {
        if (marks.size) localStorage.setItem(STORAGE_PREFIX + bingo.id, JSON.stringify([...marks]));
        else localStorage.removeItem(STORAGE_PREFIX + bingo.id);
    } catch {
        // Storage blocked or full: the marks still last for the visit.
    }
}

/**
 * Cells of a bingo in display order, each one with its 1-based [row, col] (null = let the
 * screen grid place it; the PNG then uses `columns`).
 */
function layoutCells(bingo) {
    const layout = bingo.layout || { type: "grid" };
    if (layout.type === "shape") {
        return bingo.items
            .filter((item) => layout.cells[itemId(item)])
            .map((item) => ({ item, position: layout.cells[itemId(item)] }));
    }
    let items = bingo.items;
    if (layout.type === "ordered") {
        const rank = new Map(layout.order.map((key, index) => [key, index]));
        items = [...items].sort((a, b) => (rank.get(itemId(a)) ?? Infinity) - (rank.get(itemId(b)) ?? Infinity));
    }
    return items.map((item) => ({ item, position: null }));
}

/**
 * Builds one bingo cell (button with its icon). With `showNames` the name is visible under the
 * icon; otherwise it is only the native tooltip ("title") and the "aria-label". In both cases
 * the text stays in ".bingo-card-title", which buildBingoCanvas() writes on the PNG. An item
 * without image (img: null) shows the `placeholder` icon of its bingo (data-placeholder on the
 * card), or keeps an empty slot of the same size when the bingo has none.
 */
function buildCard(bingo, item, position) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "bingo-card";
    if (position) {
        card.style.gridRow = String(position[0]);
        card.style.gridColumn = String(position[1]);
    }
    card.dataset.id = itemId(item);
    if (item.tags?.length) card.dataset.tags = item.tags.join(" ");
    if (item.dlc) card.dataset.dlc = item.dlc;
    if (item.frame) card.dataset.frame = item.frame;

    const id = itemId(item);
    const isMarked = marksOf(bingo).has(id);
    card.classList.toggle("is-marked", isMarked);
    card.setAttribute("aria-pressed", String(isMarked));

    const name = itemName(item);
    card.title = name;
    card.setAttribute("aria-label", name);

    const image = item.img || bingo.placeholder;
    if (!item.img && image) card.dataset.placeholder = "true";

    let icon;
    if (image) {
        icon = document.createElement("img");
        // CORS request, so the remote icons do not taint the canvas of the PNG download.
        icon.crossOrigin = "anonymous";
        icon.addEventListener("error", () => card.classList.add("is-image-missing"));
        icon.src = `${IMAGE_BASE}${image}`;
        icon.alt = "";
        icon.loading = "lazy";
    } else {
        icon = document.createElement("span");
        icon.className = "bingo-card-slot";
        card.classList.add("is-image-missing");
    }

    const title = document.createElement("span");
    title.className = bingo.showNames ? "bingo-card-title bingo-card-title--visible" : "bingo-card-title";
    title.textContent = name;

    card.append(icon, title);

    card.addEventListener("click", () => {
        const nowMarked = card.classList.toggle("is-marked");
        card.setAttribute("aria-pressed", String(nowMarked));
        const marks = marksOf(bingo);
        if (nowMarked) marks.add(id);
        else marks.delete(id);
        saveMarks(bingo);
    });

    return card;
}

/** Fills the selector with every bingo of BINGOS, in the current language. */
function renderSelector() {
    if (!typeSelect) return;
    typeSelect.replaceChildren(...BINGOS.map((bingo) => {
        const option = document.createElement("option");
        option.value = bingo.id;
        option.textContent = t(currentLang, bingo.titleKey);
        return option;
    }));
    typeSelect.value = currentBingo.id;
}

/** Repaints the whole board of the selected bingo. */
function renderGrid() {
    if (!grid) return;
    const bingo = currentBingo;
    const layout = bingo.layout || { type: "grid" };
    const cells = layoutCells(bingo);

    grid.className = `bingo-grid bingo-grid--${bingo.id} bingo-grid--${layout.type}`;
    // Small icons also get tighter padding and gaps (the civics board).
    grid.classList.toggle("bingo-grid--compact", bingo.iconSize < 80);
    grid.style.setProperty("--bingo-cell", `${bingo.iconSize}px`);
    if (layout.type === "shape") {
        grid.style.setProperty("--bingo-shape-columns", String(layout.columns));
        grid.style.setProperty("--bingo-shape-rows", String(layout.rows));
    } else {
        grid.style.removeProperty("--bingo-shape-columns");
        grid.style.removeProperty("--bingo-shape-rows");
    }
    grid.dataset.bingo = bingo.id;

    if (descriptionEl) descriptionEl.textContent = bingo.descriptionKey ? t(currentLang, bingo.descriptionKey) : "";

    grid.replaceChildren();

    const hasEntries = cells.length > 0;
    grid.hidden = !hasEntries;
    if (emptyMessage) emptyMessage.hidden = hasEntries;
    if (downloadButton) downloadButton.disabled = !hasEntries;
    if (clearButton) clearButton.disabled = !hasEntries;

    cells.forEach(({ item, position }) => grid.append(buildCard(bingo, item, position)));
}

/** Longest wait for the icons before drawing the PNG: an icon still loading is drawn as an empty cell. */
const ICON_WAIT_MS = 5000;

/** Waits for an image to load, forcing the load if it was "lazy". */
function waitForImage(img) {
    // "complete" is also true for an icon that already failed: do not wait for it forever.
    if (!img || img.complete) return Promise.resolve();
    return new Promise((resolve) => {
        img.loading = "eager";
        img.addEventListener("load", () => resolve(), { once: true });
        img.addEventListener("error", () => resolve(), { once: true });
    });
}

/** Reads a CSS variable of the current theme, with a fallback. */
function readThemeColor(name, fallback) {
    const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return value || fallback;
}

/** Splits a text into lines that fit a maximum width inside the canvas. */
function wrapText(ctx, text, maxWidth) {
    const words = text.split(/\s+/);
    const lines = [];
    let line = "";
    words.forEach((word) => {
        const candidate = line ? `${line} ${word}` : word;
        if (line && ctx.measureText(candidate).width > maxWidth) {
            lines.push(line);
            line = word;
        } else {
            line = candidate;
        }
    });
    if (line) lines.push(line);
    return lines;
}

/** [row, col] (0-based) of every card on the PNG, and the size of the board in cells. */
function canvasPositions(bingo, count) {
    const layout = bingo.layout || { type: "grid" };
    if (layout.type === "shape") {
        const cells = layoutCells(bingo);
        return { cols: layout.columns, rows: layout.rows, positions: cells.map(({ position }) => [position[0] - 1, position[1] - 1]) };
    }
    const cols = layout.columns || DEFAULT_COLUMNS;
    const positions = Array.from({ length: count }, (_, index) => [Math.floor(index / cols), index % cols]);
    return { cols, rows: Math.ceil(count / cols), positions };
}

/**
 * Grey copy of an icon on its own small canvas (size x size px). The filter is applied here and
 * not on the PNG canvas: a filter on the big canvas filters a layer of the whole canvas on every
 * draw, which took over a minute for the 226 civics.
 */
function grayscaleIcon(img, size) {
    const icon = document.createElement("canvas");
    icon.width = size;
    icon.height = size;
    const iconCtx = icon.getContext("2d");
    iconCtx.imageSmoothingQuality = "high";
    iconCtx.filter = "grayscale(100%)";
    iconCtx.drawImage(img, 0, 0, size, size);
    return icon;
}

/** Draws a <canvas> with every cell of the visible bingo and its current marks. */
async function buildBingoCanvas() {
    const bingo = currentBingo;
    const cards = grid.querySelectorAll(".bingo-card");
    const { cols, rows, positions } = canvasPositions(bingo, cards.length);
    const cellImage = bingo.png?.cellImage ?? DEFAULT_PNG_IMAGE;
    const showTitles = bingo.png?.names ?? true;
    const cellPadding = 10;
    const titleLines = 2;
    const lineHeight = 13;
    const cellWidth = cellImage + cellPadding * 2;
    // Without names the cell is a square around its icon.
    const cellHeight = showTitles ? cellImage + cellPadding + titleLines * lineHeight + cellPadding : cellWidth;
    const headerHeight = 78;
    const outerPadding = 24;
    // Oversampling: the canvas is drawn at twice the resolution (the coordinates below stay in
    // logical pixels thanks to ctx.scale) for a sharper PNG.
    const SCALE = 2;

    const background = readThemeColor("--background", "#07110c");
    const surface = readThemeColor("--surface", "#0c1911");
    const line = readThemeColor("--line", "#294836");
    const text = readThemeColor("--text", "#e1f2df");
    const muted = readThemeColor("--muted", "#91af99");
    const accent = readThemeColor("--accent", "#a7f56a");
    // Border of framed cells (item.frame), the colours of the tech tree kinds.
    const frames = { rare: "#b98cff", dangerous: readThemeColor("--danger", "#ff8a7a") };

    // A stalled icon request (slow network, CDN that never answers) must not block the download.
    const iconsReady = Promise.all(Array.from(cards).map((card) => waitForImage(card.querySelector("img"))));
    await Promise.race([iconsReady, new Promise((resolve) => setTimeout(resolve, ICON_WAIT_MS))]);

    const canvas = document.createElement("canvas");
    canvas.width = (outerPadding * 2 + cols * cellWidth) * SCALE;
    canvas.height = (outerPadding * 2 + headerHeight + rows * cellHeight) * SCALE;
    const ctx = canvas.getContext("2d");
    ctx.scale(SCALE, SCALE);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";

    ctx.fillStyle = background;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    const canvasTitle = t(currentLang, "bingoHeading").toUpperCase();
    const canvasSubtitle = `Codex Ignis · ${t(currentLang, bingo.titleKey)}`;

    ctx.textBaseline = "top";
    ctx.fillStyle = text;
    ctx.font = "700 24px monospace";
    ctx.fillText(canvasTitle, outerPadding, outerPadding);
    ctx.fillStyle = muted;
    ctx.font = "12px monospace";
    ctx.fillText(canvasSubtitle, outerPadding, outerPadding + 32);

    cards.forEach((card, index) => {
        const [row, col] = positions[index];
        const x = outerPadding + col * cellWidth;
        const y = outerPadding + headerHeight + row * cellHeight;
        const isMarked = card.classList.contains("is-marked");
        const img = card.querySelector("img");
        const title = card.querySelector(".bingo-card-title").textContent;

        ctx.fillStyle = surface;
        ctx.fillRect(x, y, cellWidth, cellHeight);
        const frame = frames[card.dataset.frame];
        ctx.lineWidth = isMarked || frame ? 3 : 1;
        ctx.strokeStyle = isMarked ? accent : frame || line;
        ctx.strokeRect(x + 1, y + 1, cellWidth - 2, cellHeight - 2);

        const hasIcon = Boolean(img && img.complete && img.naturalWidth > 0);
        if (hasIcon) {
            ctx.drawImage(isMarked ? img : grayscaleIcon(img, cellImage * SCALE), x + cellPadding, y + cellPadding, cellImage, cellImage);
        }
        // Without names, only a cell with no icon gets its name (in the middle), as on screen.
        if (!showTitles && hasIcon) return;

        ctx.fillStyle = isMarked ? accent : muted;
        ctx.font = "10px monospace";
        ctx.textAlign = "center";
        const lines = wrapText(ctx, title, cellWidth - cellPadding * 1.5).slice(0, titleLines);
        const textStartY = showTitles ? y + cellPadding + cellImage + 6 : y + (cellHeight - lines.length * lineHeight) / 2;
        lines.forEach((textLine, i) => {
            ctx.fillText(textLine, x + cellWidth / 2, textStartY + i * lineHeight);
        });
        ctx.textAlign = "left";
    });

    return canvas;
}

if (downloadButton) {
    downloadButton.addEventListener("click", async () => {
        if (!grid.querySelector(".bingo-card")) return;
        downloadButton.disabled = true;
        if (downloadStatus) downloadStatus.textContent = "";
        try {
            const canvas = await buildBingoCanvas();
            // A Blob URL instead of a data URL: large bingos (226 civics) give a PNG of several MB,
            // which a data URL may silently fail to hold ("data:," and no download).
            const blob = await new Promise((resolve, reject) => canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("empty canvas"))), "image/png"));
            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.download = `bingo-${currentBingo.fileSlug}-stellaris.png`;
            link.href = url;
            link.click();
            setTimeout(() => URL.revokeObjectURL(url), 10000);
        } catch (error) {
            if (downloadStatus) downloadStatus.textContent = t(currentLang, "bingoDownloadError");
        } finally {
            downloadButton.disabled = !grid.querySelector(".bingo-card");
        }
    });
}

if (clearButton) {
    clearButton.addEventListener("click", () => {
        marksOf(currentBingo).clear();
        saveMarks(currentBingo);
        renderGrid();
    });
}

if (typeSelect) {
    typeSelect.addEventListener("change", () => {
        currentBingo = BINGOS.find((bingo) => bingo.id === typeSelect.value) || BINGOS[0];
        renderGrid();
    });
}

onLanguageChange((lang) => {
    currentLang = lang;
    renderSelector();
    renderGrid();
});

applyPageTranslations();
renderSelector();
renderGrid();
