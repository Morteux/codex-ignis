/**
 * The in-game ethics wheel: position and icon of every ethic, shared by the simulator's empire
 * tab (js/empire.js, through js/empire-data.js) and the ethics bingo (js/bingo-data.js, P24.3).
 * The ids are those of ETHIC_OPTIONS (js/empire-data.js); the name of each one is the i18n key
 * "ethic" + Id (js/i18n-empire-names.js).
 */

/**
 * The wheel as seen in the game (the wiki shows it in the same 5×5 grid): fanatic ethics on the
 * outer ring, moderate ones inside, every axis is a diameter through the centre and gestalt
 * consciousness is in the centre. [row, column] start at 1.
 */
export const ETHIC_WHEEL = {
  fanaticSpiritualist: [1, 1], fanaticMilitarist: [1, 3], fanaticXenophobe: [1, 5],
  spiritualist: [2, 2], militarist: [2, 3], xenophobe: [2, 4],
  fanaticAuthoritarian: [3, 1], authoritarian: [3, 2], gestaltConsciousness: [3, 3], egalitarian: [3, 4], fanaticEgalitarian: [3, 5],
  xenophile: [4, 2], pacifist: [4, 3], materialist: [4, 4],
  fanaticXenophile: [5, 1], fanaticPacifist: [5, 3], fanaticMaterialist: [5, 5]
};

/**
 * The wheel with the eight Absolute ethics of 4.6.0 (T2532, owner 2026-11-29: an outer ring beyond
 * the fanatic ethics; T2537: also the simulator's wheel). ETHIC_WHEEL moves one cell inwards into a
 * 7×7 grid and each Absolute ethic sits on the ring outside, on the same axis as its fanatic ethic
 * (corners and middle of each side). Every Absolute ethic follows its fanatic one in the key order.
 */
export const ETHIC_WHEEL_SIZE = 7;
const ETHIC_WHEEL_CENTRE = 4;
export const ETHIC_WHEEL_WITH_ABSOLUTES = {};
for (const [id, [row, column]] of Object.entries(ETHIC_WHEEL)) {
  const cell = [row + 1, column + 1];
  ETHIC_WHEEL_WITH_ABSOLUTES[id] = cell;
  if (id.startsWith("fanatic")) {
    // [2, 2] -> [1, 1], [2, 4] -> [1, 4], [4, 6] -> [4, 7]...: one more step out along the axis.
    const out = (value) => value + Math.sign(value - ETHIC_WHEEL_CENTRE);
    ETHIC_WHEEL_WITH_ABSOLUTES[`absolute${id.slice("fanatic".length)}`] = [out(cell[0]), out(cell[1])];
  }
}

/** Icon of every ethic (ethics/ folder of StellarisAssets; T2523: the icons of the 4.6.0 game files). */
export const ETHIC_ICONS = {
  xenophile: "ethics/Ethic_xenophile.png", fanaticXenophile: "ethics/Fanatic_xenophile.png",
  xenophobe: "ethics/Ethic_xenophobe.png", fanaticXenophobe: "ethics/Fanatic_xenophobe.png",
  militarist: "ethics/Ethic_militarist.png", fanaticMilitarist: "ethics/Fanatic_militarist.png",
  pacifist: "ethics/Ethic_pacifist.png", fanaticPacifist: "ethics/Fanatic_pacifist.png",
  materialist: "ethics/Ethic_materialist.png", fanaticMaterialist: "ethics/Fanatic_materialist.png",
  spiritualist: "ethics/Ethic_spiritualist.png", fanaticSpiritualist: "ethics/Fanatic_spiritualist.png",
  egalitarian: "ethics/Ethic_egalitarian.png", fanaticEgalitarian: "ethics/Fanatic_egalitarian.png",
  authoritarian: "ethics/Ethic_authoritarian.png", fanaticAuthoritarian: "ethics/Fanatic_authoritarian.png",
  gestaltConsciousness: "ethics/Gestalt_consciousness.png",
  absoluteSpiritualist: "ethics/Absolute_spiritualist.png", absoluteMilitarist: "ethics/Absolute_militarist.png",
  absoluteXenophobe: "ethics/Absolute_xenophobe.png", absoluteAuthoritarian: "ethics/Absolute_authoritarian.png",
  absoluteEgalitarian: "ethics/Absolute_egalitarian.png", absoluteXenophile: "ethics/Absolute_xenophile.png",
  absolutePacifist: "ethics/Absolute_pacifist.png", absoluteMaterialist: "ethics/Absolute_materialist.png"
};
