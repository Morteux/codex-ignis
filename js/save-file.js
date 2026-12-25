/**
 * T5615: opens a Stellaris saved game (.sav) in the browser. Shared by every save reader (js/save-readers/).
 *
 * A .sav is a zip with two text files in the game's script format: `meta` (version, empire name, date) and `gamestate`
 * (the whole galaxy). Nothing leaves the user's device: the file is read here and only the parts a reader asks for are
 * parsed (a late game gamestate holds tens of megabytes).
 *
 *  - readSaveArchive(bytes) → { meta, gamestate } texts (stored or deflate entries; DecompressionStream "deflate-raw").
 *  - topLevelBlock(text, key) → { start, end } of the `{ … }` of a top-level key (the first one), or null.
 *  - childBlock(text, block, id) → the block of the direct child `id = { … }` of a block, or null.
 *  - parseBlock(text, block) → node: a list of [key, value] pairs (key null for bare values; value a string without its
 *    quotes, or another node). Helpers: get, getAll, values, node.
 */

const EOCD_SIGNATURE = 0x06054b50;
const CENTRAL_SIGNATURE = 0x02014b50;
const LOCAL_SIGNATURE = 0x04034b50;

export class SaveFileError extends Error {
  constructor(code, detail) {
    super(code);
    this.code = code; // "notZip" | "noGamestate" | "compression" | "format"
    this.detail = detail;
  }
}

async function inflateRaw(bytes) {
  if (typeof DecompressionStream !== "function") throw new SaveFileError("compression");
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate-raw"));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}

/** Entries of the zip `bytes` (Uint8Array): { name: Uint8Array }. Throws SaveFileError("notZip") when it is not a zip. */
async function unzip(bytes) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let eocd = -1;
  for (let i = bytes.length - 22; i >= Math.max(0, bytes.length - 22 - 65535); i -= 1) {
    if (view.getUint32(i, true) === EOCD_SIGNATURE) { eocd = i; break; }
  }
  if (eocd < 0) throw new SaveFileError("notZip");
  const count = view.getUint16(eocd + 10, true);
  let offset = view.getUint32(eocd + 16, true);
  const decoder = new TextDecoder();
  const files = {};
  for (let n = 0; n < count; n += 1) {
    if (offset + 46 > bytes.length || view.getUint32(offset, true) !== CENTRAL_SIGNATURE) throw new SaveFileError("notZip");
    const method = view.getUint16(offset + 10, true);
    const compressedSize = view.getUint32(offset + 20, true);
    const nameLength = view.getUint16(offset + 28, true);
    const extraLength = view.getUint16(offset + 30, true);
    const commentLength = view.getUint16(offset + 32, true);
    const localOffset = view.getUint32(offset + 42, true);
    const name = decoder.decode(bytes.subarray(offset + 46, offset + 46 + nameLength));
    offset += 46 + nameLength + extraLength + commentLength;
    if (view.getUint32(localOffset, true) !== LOCAL_SIGNATURE) throw new SaveFileError("notZip");
    const dataStart = localOffset + 30 + view.getUint16(localOffset + 26, true) + view.getUint16(localOffset + 28, true);
    const data = bytes.subarray(dataStart, dataStart + compressedSize);
    if (method === 0) files[name] = data;
    else if (method === 8) files[name] = await inflateRaw(data);
    else throw new SaveFileError("compression", method);
  }
  return files;
}

/** { meta, gamestate } texts of a .sav (ArrayBuffer or Uint8Array). */
export async function readSaveArchive(buffer) {
  const bytes = buffer instanceof Uint8Array ? buffer : new Uint8Array(buffer);
  const files = await unzip(bytes);
  if (!files.gamestate) throw new SaveFileError("noGamestate");
  const decoder = new TextDecoder("utf-8");
  return { meta: files.meta ? decoder.decode(files.meta) : "", gamestate: decoder.decode(files.gamestate) };
}

/** Index just after the `}` that closes the `{` at `open` (quoted strings are skipped). */
function closeOf(text, open) {
  let depth = 0;
  for (let i = open; i < text.length; i += 1) {
    const c = text.charCodeAt(i);
    if (c === 34) { // "
      i += 1;
      while (i < text.length && text.charCodeAt(i) !== 34) i += text.charCodeAt(i) === 92 ? 2 : 1;
    } else if (c === 123) depth += 1;
    else if (c === 125) {
      depth -= 1;
      if (depth === 0) return i + 1;
    }
  }
  throw new SaveFileError("format", "unclosed block");
}

/** The `{` that follows `key=` at `from` (spaces allowed), or -1 when the value is not a block. */
function openAfter(text, from) {
  let i = from;
  while (i < text.length && /\s/.test(text[i])) i += 1;
  return text[i] === "{" ? i : -1;
}

/** Block { start, end } of the first top-level `key = { … }` (keys of the gamestate start a line), or null. */
export function topLevelBlock(text, key) {
  const marker = `${key}=`;
  const next = (from) => { const at = text.indexOf(`\n${marker}`, from); return at === -1 ? -1 : at + 1; };
  let keyStart = text.startsWith(marker) ? 0 : next(0);
  while (keyStart !== -1) {
    const open = openAfter(text, keyStart + marker.length);
    if (open !== -1) return { start: open, end: closeOf(text, open) };
    keyStart = next(keyStart);
  }
  return null;
}

/** Calls fn(key, valueStart, valueEnd, isBlock) for every direct child of the block; stops when fn returns true. */
function eachChild(text, block, fn) {
  let i = block.start + 1;
  const end = block.end - 1;
  const word = /[^\s{}="]+|"(?:[^"\\]|\\.)*"/y;
  while (i < end) {
    const c = text[i];
    if (/\s/.test(c)) { i += 1; continue; }
    if (c === "{") {
      const close = closeOf(text, i);
      if (fn(null, i, close, true)) return;
      i = close;
      continue;
    }
    word.lastIndex = i;
    const m = word.exec(text);
    if (!m) { i += 1; continue; }
    let j = word.lastIndex;
    while (j < end && /\s/.test(text[j])) j += 1;
    if (text[j] !== "=") {
      if (fn(null, i, word.lastIndex, false)) return;
      i = word.lastIndex;
      continue;
    }
    const key = m[0].startsWith("\"") ? m[0].slice(1, -1) : m[0];
    j += 1;
    while (j < end && /\s/.test(text[j])) j += 1;
    if (text[j] === "{") {
      const close = closeOf(text, j);
      if (fn(key, j, close, true)) return;
      i = close;
    } else {
      word.lastIndex = j;
      const v = word.exec(text);
      const valueEnd = v ? word.lastIndex : j + 1;
      if (fn(key, j, valueEnd, false)) return;
      i = valueEnd;
    }
  }
}

/** Block of the direct child `id = { … }` of `block` (the first one), or null. */
export function childBlock(text, block, id) {
  if (!block) return null;
  let found = null;
  const wanted = String(id);
  eachChild(text, block, (key, start, end, isBlock) => {
    if (key === wanted && isBlock) { found = { start, end }; return true; }
    return false;
  });
  return found;
}

const TOKEN = /"((?:[^"\\]|\\.)*)"|([{}=])|([^\s{}="]+)/g;

/** Node of a block: [[key, value]…], value a string or a node. */
export function parseBlock(text, block) {
  if (!block) return null;
  TOKEN.lastIndex = block.start + 1;
  const stack = [[]];
  let pendingKey = null;
  let last = null; // last bare value of the current node, which may turn into a key
  const limit = block.end - 1;
  let m;
  while (TOKEN.lastIndex < limit && (m = TOKEN.exec(text)) && m.index < limit) {
    const node = stack[stack.length - 1];
    if (m[2] === "{") {
      const child = [];
      node.push([pendingKey, child]);
      pendingKey = null; last = null;
      stack.push(child);
    } else if (m[2] === "}") {
      if (stack.length > 1) stack.pop();
      pendingKey = null; last = null;
    } else if (m[2] === "=") {
      if (last) { node.pop(); pendingKey = last; last = null; }
    } else {
      const value = m[1] !== undefined ? m[1] : m[3];
      if (pendingKey !== null) { node.push([pendingKey, value]); pendingKey = null; last = null; }
      else { node.push([null, value]); last = value; }
    }
  }
  return stack[0];
}

/** First value of `key` in a node (undefined when missing). */
export const get = (node, key) => (node || []).find(([k]) => k === key)?.[1];
/** Every value of `key` in a node. */
export const getAll = (node, key) => (node || []).filter(([k]) => k === key).map(([, v]) => v);
/** Bare values of a node (`{ a b c }` → ["a", "b", "c"]). */
export const values = (node) => (Array.isArray(node) ? node.filter(([k]) => k === null).map(([, v]) => v) : []);
/** Child node of `key`, or [] (never null, to chain). */
export const node = (parent, key) => { const v = get(parent, key); return Array.isArray(v) ? v : []; };
