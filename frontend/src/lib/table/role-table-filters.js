const LIST_FILTERS = [
  { type: 'scope' },
  { type: 'year' },
  { type: 'search', placeholder: 'Search faculty...' },
]

const FACULTY_FILTERS = [
  ...LIST_FILTERS.filter((filter) => filter.type !== 'scope'),
  { type: 'select', key: 'department', label: 'Department' },
  { type: 'select', key: 'rank', label: 'Rank' },
  { type: 'select', key: 'track', label: 'Track' },
]

const REVIEW_FILTERS = [
  ...LIST_FILTERS,
  { type: 'select', key: 'department', label: 'Department' },
]

// Letters split into the ones still owing your response and the ones you finished.
const LETTER_RESPONSE_FILTERS = [
  {
    type: 'scope',
    needsActionLabel: 'Responses to FET letters',
    finishedLabel: 'Completed responses',
    defaultScope: 'needs-action',
    hasAllChip: false,
    isTabs: true,
  },
  ...REVIEW_FILTERS.filter((filter) => filter.type !== 'scope'),
]

// A&T, Provost, and President packet lists only show packets at their stage, so they skip the scope pills.
const PACKET_FILTERS = REVIEW_FILTERS.filter((filter) => filter.type !== 'scope')

// Provost and President current packets stay until the review is final, whatever year it started, so no year filter.
const CURRENT_PACKET_FILTERS = PACKET_FILTERS.filter((filter) => filter.type !== 'year')

const FET_STEP_OPTIONS = [
  { value: 'dossier', label: 'Review faculty dossier' },
  { value: 'observation', label: 'Course observations' },
  { value: 'comprehensive', label: 'Comprehensive review' },
  { value: 'letter', label: 'Letter of Recommendation' },
  { value: 'responses', label: 'Responses' },
  { value: 'packet', label: 'Final FET packet' },
  { value: 'forwarded', label: 'A&T committee' },
]

const FET_TEAM_FILTERS = [
  { type: 'scope', currentLabel: 'Current', finishedLabel: 'Finished', defaultScope: 'current' },
  ...REVIEW_FILTERS.filter((filter) => filter.type !== 'scope'),
  { type: 'select', key: 'fetStep', label: 'Step', emptyLabel: 'All steps', options: FET_STEP_OPTIONS },
  { type: 'select', key: 'pace', label: 'Pace', emptyLabel: 'All due dates', options: ['Behind', 'On track'] },
]

const FET_TEAM_LIST_OPTIONS = [
  { value: 'fet-progress', label: 'Current teams' },
  { value: 'past-fet', label: 'Past teams' },
]

const ADMIN_FET_TEAM_FILTERS = [
  { type: 'view', label: 'Teams', value: 'fet-progress', options: FET_TEAM_LIST_OPTIONS },
  { type: 'year' },
  { type: 'search', placeholder: 'Search faculty...' },
  { type: 'select', key: 'department', label: 'Department' },
  { type: 'select', key: 'reviewType', label: 'Review type' },
  { type: 'select', key: 'pace', label: 'Pace', emptyLabel: 'All due dates', options: ['Behind', 'On track'] },
]

const PAST_FET_TEAM_FILTERS = [
  { type: 'search', placeholder: 'Search faculty...' },
  { type: 'view', label: 'Teams', value: 'past-fet', options: FET_TEAM_LIST_OPTIONS },
  { type: 'select', key: 'year', label: 'Year', emptyLabel: 'All years' },
  { type: 'select', key: 'department', label: 'Department' },
  { type: 'select', key: 'division', label: 'Division' },
  { type: 'select', key: 'reviewType', label: 'Review type' },
  { type: 'select', key: 'fetOutcome', label: 'Outcome', emptyLabel: 'All outcomes' },
]

const CARD_FILTERS = [
  { type: 'search', placeholder: 'Search faculty...' },
  { type: 'select', key: 'reviewType', label: 'Review type' },
  { type: 'select', key: 'department', label: 'Department' },
  { type: 'select', key: 'division', label: 'Division' },
]

const TRACK_GROUP_FILTER = {
  type: 'select',
  key: 'trackGroup',
  label: 'Track',
  emptyLabel: 'All faculty',
  options: [
    { value: 'tenure-track', label: 'Tenure track' },
    { value: 'non-tenure-track', label: 'Non-tenure track' },
  ],
}

const ALL_FACULTY_FILTERS = [...CARD_FILTERS, TRACK_GROUP_FILTER]

const ACTION_PLAN_FILTERS = [
  ...CARD_FILTERS,
  { type: 'select', key: 'actionPlanStatus', label: 'Action plan', emptyLabel: 'All', options: ['On file', 'None'] },
]

// Hover text for the needs-FET Year choice, worded for whichever option is showing.
function needsFetYearHint(year) {
  if (!year) {
    return 'Current: everyone waiting on a FET right now, plus anyone up for review later this academic year. '
      + 'That is reviews already started without a team from any year, faculty whose review semester has '
      + 'started without a review, and those whose semester is still to come this year (Upcoming).'
  }

  return `${year}: everyone up for review that year. That is every FET review started that year, `
    + 'and tenure-track faculty whose Interim or Tenure semester falls in it without that review yet.'
}

// The admin list also projects advancement, so its Year hint says so.
function adminNeedsFetYearHint(year) {
  const advancementNote = year
    ? ' It also lists faculty who become eligible for advancement that year.'
    : ' It also lists faculty eligible for advancement by the end of this year, opted in or not.'

  return needsFetYearHint(year) + advancementNote
}

const NEEDS_FET_FILTERS = [
  { type: 'search', placeholder: 'Search faculty...' },
  { type: 'select', key: 'year', label: 'Year', emptyLabel: 'Current', isPinned: true, hint: needsFetYearHint },
  ...CARD_FILTERS.filter((filter) => filter.type !== 'search'),
  { type: 'select', key: 'dean', label: 'Dean' },
]

const ADMIN_NEEDS_FET_FILTERS = [
  ...NEEDS_FET_FILTERS.map((filter) => (filter.key === 'year' ? { ...filter, hint: adminNeedsFetYearHint } : filter)),
  { type: 'select', key: 'advancement', label: 'Advancement', emptyLabel: 'All' },
]

export {
  LIST_FILTERS,
  FACULTY_FILTERS,
  REVIEW_FILTERS,
  LETTER_RESPONSE_FILTERS,
  PACKET_FILTERS,
  CURRENT_PACKET_FILTERS,
  FET_STEP_OPTIONS,
  FET_TEAM_FILTERS,
  ADMIN_FET_TEAM_FILTERS,
  PAST_FET_TEAM_FILTERS,
  NEEDS_FET_FILTERS,
  ADMIN_NEEDS_FET_FILTERS,
  CARD_FILTERS,
  ALL_FACULTY_FILTERS,
  ACTION_PLAN_FILTERS,
}
