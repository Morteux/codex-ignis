/**
 * Planet simulator, Overlord and branch offices tab (T5601): everything another empire builds on this colony, in two
 * parts, each with its own owner and rules (GDD §5.2):
 *  - the overlord's holdings (js/planet-sim-holdings-ui.js): the overlord is any empire; this empire is its subject;
 *  - the branch office (js/branch-offices-ui.js): the owner is a megacorporation.
 *
 * P19.6: the branch office owner can be a saved empire profile that is a megacorporation. While that profile
 * exists and is still corporate, its current civics (only BRANCH_OWNER_CIVICS, at most 3) and name
 * replace the copy in `branchOffice`; if it is deleted or stops being corporate, the copy is kept.
 * T5601: the overlord can be any saved empire profile, with the same rule (authority, ethics, civics and name copied).
 */

import { getLang } from "./page-shell.js";
import { branchSlotCount, branchOwnerContext, sanitizeOwnerCivics, isBranchOwnerProfile } from "./branch-office-data.js";
import { OVERLORD_ORIGINS } from "./overlord-holding-data.js";
import { renderBranchOffices } from "./branch-offices-ui.js";
import { renderOverlordHoldings } from "./planet-sim-holdings-ui.js";
import { getEmpire, listEmpires, onEmpiresChange } from "./empire-profiles.js";
import { refresh } from "./planet-sim.js";
import { branchHostBlock, currentCapital, requirementContext } from "./planet-sim-rules.js";
import { branchOffice, overlordHoldings } from "./planet-sim-state.js";
import { describeUnmetRule } from "./planet-sim-text.js";

const branchesEl = document.querySelector("#branch-offices");
const holdingsEl = document.querySelector("#overlord-holdings");

/** Copies the owner profile's civics and name into the branch office; returns whether anything changed. */
export function syncBranchOwner() {
  if (!branchOffice.ownerEmpireId) return false;
  const profile = getEmpire(branchOffice.ownerEmpireId);
  if (!isBranchOwnerProfile(profile)) return false;
  const civicIds = sanitizeOwnerCivics(profile.civicIds);
  const illegal = branchOffice.illegal && civicIds.includes("civicCriminalHeritage");
  const changed = profile.name !== branchOffice.ownerEmpireName || illegal !== branchOffice.illegal
    || civicIds.join() !== branchOffice.ownerCivicIds.join();
  Object.assign(branchOffice, { ownerEmpireName: profile.name, ownerCivicIds: civicIds, illegal });
  return changed;
}

/** T5601: copies the overlord profile (authority, ethics, civics, name; its origin when it has one) into the holdings; returns whether anything changed. */
export function syncHoldingOwner() {
  if (!overlordHoldings.ownerEmpireId) return false;
  const profile = getEmpire(overlordHoldings.ownerEmpireId);
  if (!profile) return false;
  const next = {
    ownerEmpireName: profile.name, ownerAuthorityId: profile.authorityId || null,
    ownerEthicIds: [...(profile.ethicIds || [])], ownerCivicIds: [...(profile.civicIds || [])].slice(0, 3),
    ownerOriginId: OVERLORD_ORIGINS.some((origin) => origin.id === profile.originId) ? profile.originId : overlordHoldings.ownerOriginId
  };
  const changed = Object.entries(next).some(([key, value]) => JSON.stringify(value) !== JSON.stringify(overlordHoldings[key]));
  Object.assign(overlordHoldings, next);
  return changed;
}

function selectOwnerEmpire(empireId) {
  if (!empireId) {
    // Custom owner: the copied civics stay as an editable starting point.
    Object.assign(branchOffice, { ownerEmpireId: null, ownerEmpireName: null });
  } else {
    branchOffice.ownerEmpireId = empireId;
    syncBranchOwner();
  }
  refresh();
}

function selectOverlordEmpire(empireId) {
  if (!empireId) {
    Object.assign(overlordHoldings, { ownerEmpireId: null, ownerEmpireName: null });
  } else {
    overlordHoldings.ownerEmpireId = empireId;
    syncHoldingOwner();
  }
  refresh();
}

let lastTotals = null;

// A linked owner may change (civics, name, gone) → full refresh; otherwise only the owner lists change.
onEmpiresChange(() => {
  const branchChanged = syncBranchOwner() || branchOffice.ownerEmpireId;
  const holdingChanged = syncHoldingOwner() || overlordHoldings.ownerEmpireId;
  if (branchChanged || holdingChanged) refresh();
  else renderBranchTab(lastTotals);
});

function renderHoldingsPart() {
  const linked = Boolean(overlordHoldings.ownerEmpireId) && Boolean(getEmpire(overlordHoldings.ownerEmpireId));
  renderOverlordHoldings(holdingsEl, {
    lang: getLang(),
    ownerEmpires: listEmpires().map((profile) => ({ id: profile.id, name: profile.name })),
    ownerStatus: overlordHoldings.ownerEmpireId ? (linked ? "linked" : "missing") : "custom",
    originLocked: linked && OVERLORD_ORIGINS.some((origin) => origin.id === getEmpire(overlordHoldings.ownerEmpireId).originId),
    onChange: (patch) => { Object.assign(overlordHoldings, patch); refresh(); },
    onOwnerEmpireChange: selectOverlordEmpire,
    onSlotChange: (index, buildingId) => { overlordHoldings.slots[index] = buildingId; refresh(); }
  });
}

export function renderBranchTab(totals) {
  lastTotals = totals;
  renderHoldingsPart();
  if (!branchesEl) return;
  const linked = Boolean(branchOffice.ownerEmpireId) && isBranchOwnerProfile(getEmpire(branchOffice.ownerEmpireId));
  renderBranchOffices(branchesEl, {
    value: totals?.branchOffice || null,
    lang: getLang(),
    branch: branchOffice,
    ownerEmpires: listEmpires().filter(isBranchOwnerProfile).map((profile) => ({ id: profile.id, name: profile.name })),
    ownerStatus: branchOffice.ownerEmpireId ? (linked ? "linked" : "missing") : "custom",
    hostBlockKey: branchHostBlock(),
    slotCount: branchSlotCount(currentCapital().tier),
    capitalTier: currentCapital().tier,
    ownerCtx: branchOwnerContext(branchOffice),
    hostCtx: requirementContext(),
    describeRule: describeUnmetRule,
    onChange: (patch) => { Object.assign(branchOffice, patch); refresh(); },
    onOwnerEmpireChange: selectOwnerEmpire,
    onSlotChange: (index, buildingId) => { branchOffice.slots[index] = buildingId; refresh(); }
  });
}
