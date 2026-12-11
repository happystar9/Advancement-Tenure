import { ACTION_PLAN_LABEL, hasActionPlanFiles } from './dossier-walk-groups.js'

const OBSERVATION_PREPARE = 'observations'

const OBSERVATION_PREPARE_NOTICE =
  'The highlighted categories are encouraged to be reviewed before creating Course Observations.'

const OBSERVATION_CATEGORY_HIGHLIGHT = 'bg-orange-100'
const OBSERVATION_CATEGORY_HOVER = 'hover:bg-orange-200'
const OBSERVATION_FILE_HIGHLIGHT = 'bg-orange-50'

const OBSERVATION_PREPARE_LABELS = [
  'Syllabi — at least the last 3 years',
  'Sample assignments and assessments',
  'Faculty Development Plan (From the last 3 years)',
  'Self-evaluations (Forms A1 and A2)',
  'Student evaluations',
]

function isObservationPrepare(value) {
  return value === OBSERVATION_PREPARE
}

function observationPrepareLabels(categories) {
  if (!hasActionPlanFiles(categories)) {
    return OBSERVATION_PREPARE_LABELS
  }

  return [...OBSERVATION_PREPARE_LABELS, ACTION_PLAN_LABEL]
}

function isObservationPrepareLabel(label, highlightedLabels) {
  return (highlightedLabels ?? []).includes(label)
}

function observationRowExpand(label, highlightedLabels, expandMode, expandTick) {
  const isHighlighted = isObservationPrepareLabel(label, highlightedLabels)

  return {
    isHighlighted,
    startsOpen: expandMode === 'all' || (expandMode === 'highlighted' && isHighlighted),
    expandTick,
    nestedStartsOpen: expandMode === 'all',
  }
}

export {
  OBSERVATION_PREPARE,
  OBSERVATION_PREPARE_NOTICE,
  OBSERVATION_CATEGORY_HIGHLIGHT,
  OBSERVATION_CATEGORY_HOVER,
  OBSERVATION_FILE_HIGHLIGHT,
  isObservationPrepare,
  isObservationPrepareLabel,
  observationPrepareLabels,
  observationRowExpand,
}
