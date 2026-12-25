/**
 * T5615 (owner, 2026-12-24, T5608): import a Stellaris saved game into Architect.
 *
 * Only saves of the current data version are accepted (DDW «Guardado»). Each data version has its own reader in
 * js/save-readers/<rulesetId>.js; the readers of older versions are kept (listed here, loaded only when used) so that a
 * page on an older data version can still read its saves. The file is read on the user's device; nothing is sent.
 *
 * openSave(buffer) → { ok: true, save, reader } | { ok: false, error, version? }
 *   errors: "notZip" | "noGamestate" | "compression" | "format" (the file), "noVersion" | "unsupportedVersion" (no
 *   reader for the save's game version), "otherVersion" (a reader exists but Architect uses another data version).
 */

import { readSaveArchive, SaveFileError } from "./save-file.js";
import { CURRENT_RULESET_ID } from "./data-version.js";

export const SAVE_READERS = [
  { rulesetId: "stellaris-pc-4.6.2", gameVersion: "4.6.2", load: () => import("./save-readers/stellaris-pc-4.6.2.js") }
];

/** Game version of a save from the `version="Name vX.Y.Z"` line of meta (or of the gamestate), or null. */
export function saveGameVersion(meta, gamestate) {
  for (const text of [meta, gamestate]) {
    const m = /(?:^|\n)version="[^"]*?v(\d+(?:\.\d+)+)"/.exec((text || "").slice(0, 4096));
    if (m) return m[1];
  }
  return null;
}

export async function openSave(buffer, rulesetId = CURRENT_RULESET_ID) {
  let save;
  try {
    save = await readSaveArchive(buffer);
  } catch (error) {
    return { ok: false, error: error instanceof SaveFileError ? error.code : "format" };
  }
  const version = saveGameVersion(save.meta, save.gamestate);
  if (!version) return { ok: false, error: "noVersion" };
  const entry = SAVE_READERS.find((reader) => reader.gameVersion === version);
  if (!entry) return { ok: false, error: "unsupportedVersion", version };
  if (entry.rulesetId !== rulesetId) return { ok: false, error: "otherVersion", version };
  return { ok: true, save, version, reader: await entry.load() };
}
