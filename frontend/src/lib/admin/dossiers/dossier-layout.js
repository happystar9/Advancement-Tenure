const NEEDS_LAYOUT = 'needs'
const ALL_FACULTY_LAYOUT = 'all-faculty'

// Open on the dossiers needing approval, unless none are waiting.
function startingDossierLayout(needsCount) {
  return needsCount === 0 ? ALL_FACULTY_LAYOUT : NEEDS_LAYOUT
}

// Once the last waiting dossier is approved, move to every faculty member, but not while a dossier is still open.
function shouldSwitchToAllFaculty({ layout, hadNeeds, needsCount, isFetching, isDetailOpen }) {
  return layout === NEEDS_LAYOUT && hadNeeds && needsCount === 0 && !isFetching && !isDetailOpen
}

export { ALL_FACULTY_LAYOUT, NEEDS_LAYOUT, shouldSwitchToAllFaculty, startingDossierLayout }
