import {
  NAME,
  NARROW_NAME,
  BADGER_ID,
  RANK,
  DEPARTMENT,
  DIVISION,
  WIDE_DEPARTMENT,
  WIDE_DIVISION,
  TRACK,
  REVIEW_TYPE,
  UPCOMING_REVIEW_TYPE,
  PACKET_REVIEW_TYPE,
  FET_STATUS,
  DEAN,
  ADVANCEMENT,
  ADVANCEMENT_PREFERENCE,
  LAST,
  DUE,
  STATUS,
  RESPONSE_STATUS,
  RESPONSE_DUE,
  FET_TEAM_COLUMNS,
  LETTER,
  FET_LEAD,
  FET_TEAM,
  FET_ROSTER,
  AT_RECOMMENDATION,
  AT_RECOMMENDATION_WITH_LETTER,
  AT_LETTER,
  PROVOST_POSITION,
  PRESIDENT_DECISION,
  SCHEDULED_REVIEW,
  STATUS_DOT,
  DUE_COUNTDOWN,
  DOSSIER_DUE,
  DOSSIER_STATUS,
  FET_ASSIGNED,
} from './role-table-columns.js'
import {
  FACULTY_FILTERS,
  REVIEW_FILTERS,
  LETTER_RESPONSE_FILTERS,
  PACKET_FILTERS,
  CURRENT_PACKET_FILTERS,
  FET_TEAM_FILTERS,
  ADMIN_FET_TEAM_FILTERS,
  PAST_FET_TEAM_FILTERS,
  NEEDS_FET_FILTERS,
  ADMIN_NEEDS_FET_FILTERS,
  CARD_FILTERS,
  ALL_FACULTY_FILTERS,
  ACTION_PLAN_FILTERS,
} from './role-table-filters.js'
import { FET_TYPE_LIST } from '../review-types.js'

const LAST_REVIEW = { ...LAST, label: 'Last review' }
const ACTION_PLAN_STATUS = { key: 'hasActionPlan', label: 'Action plan', cell: 'on-file' }
const DOSSIER_CARD_COLUMNS =[NAME, REVIEW_TYPE, DOSSIER_DUE, DEPARTMENT, DIVISION, DOSSIER_STATUS]

function letterCardAction(row) {
  if (row.isNeedsAction && !row.isResponsesClosed) {
    return { label: 'Respond to FET Letter', hint: 'Click to respond' }
  }

  if (row.ownResponseStatus === 'submitted') {
    return { label: 'View response', hint: 'Click to view response' }
  }

  return { label: 'View FET Letter', hint: 'Click to view' }
}

const FET_REVIEW_TYPES = FET_TYPE_LIST.join(',')

export const TABLES = {
  'fet-letters': {
    title: 'Responses to FET Letters',
    source: 'reviews',
    rowMode: 'navigate',
    isLetterResponse: true,
    hasCardView: true,
    cardAction: letterCardAction,
    columns: [NAME, DEPARTMENT, REVIEW_TYPE, FET_LEAD, RESPONSE_DUE, RESPONSE_STATUS],
    filters: LETTER_RESPONSE_FILTERS,
  },
  'atc-current-packets': {
    hasCardView: true, title: 'Current FET packets', source: 'reviews', hasFet: true, packets: 'atcCurrent',
    rowMode: 'navigate', emptyLabel: 'No FET packets are waiting for A&T.',
    columns: [NAME, DEPARTMENT, REVIEW_TYPE, FET_LEAD, DUE, AT_LETTER], filters: PACKET_FILTERS,
  },
  'atc-completed-packets': {
    hasCardView: true, title: 'Completed FET packets', source: 'reviews', hasFet: true, packets: 'atcCompleted',
    rowMode: 'navigate', emptyLabel: 'A&T has not finished any FET packets yet.',
    columns: [NAME, DIVISION, DEPARTMENT, REVIEW_TYPE, FET_LEAD, FET_TEAM, AT_RECOMMENDATION], filters: PACKET_FILTERS,
  },
  'provost-current-packets': {
    hasCardView: true, title: 'Current FET packets', source: 'reviews', hasFet: true, packets: 'provostCurrent', decisions: 'provost',
    allYears: true, rowMode: 'navigate', emptyLabel: 'No FET packets are waiting for the Provost.',
    columns: [NARROW_NAME, DEPARTMENT, PACKET_REVIEW_TYPE, FET_ROSTER, AT_RECOMMENDATION_WITH_LETTER], filters: CURRENT_PACKET_FILTERS,
  },
  'provost-completed-packets': {
    hasCardView: true, title: 'Completed FET packets', source: 'reviews', hasFet: true, packets: 'provostCompleted',
    rowMode: 'navigate', emptyLabel: 'No FET packets sent to the Provost have a final decision yet.',
    columns: [NARROW_NAME, DIVISION, DEPARTMENT, PACKET_REVIEW_TYPE, FET_ROSTER, AT_RECOMMENDATION_WITH_LETTER, PROVOST_POSITION], filters: PACKET_FILTERS,
  },
  'president-current-packets': {
    hasCardView: true, title: 'Current FET packets', source: 'reviews', hasFet: true, packets: 'presidentCurrent', decisions: 'president',
    allYears: true, rowMode: 'navigate', emptyLabel: 'No FET packets are waiting for the President.',
    columns: [NARROW_NAME, DEPARTMENT, PACKET_REVIEW_TYPE, FET_ROSTER, AT_RECOMMENDATION_WITH_LETTER, PROVOST_POSITION], filters: CURRENT_PACKET_FILTERS,
  },
  'president-completed-packets': {
    hasCardView: true, title: 'Completed FET packets', source: 'reviews', hasFet: true, packets: 'presidentCompleted',
    rowMode: 'navigate', emptyLabel: 'No FET packets sent to the President have a final decision yet.',
    columns: [NARROW_NAME, DIVISION, DEPARTMENT, PACKET_REVIEW_TYPE, FET_ROSTER, AT_RECOMMENDATION_WITH_LETTER, PROVOST_POSITION, PRESIDENT_DECISION],
    filters: PACKET_FILTERS,
  },
  'department-faculty': {
    title: 'Department faculty',
    source: 'faculty',
    allYears: true,
    hidesAdjuncts: true,
    rowMode: 'navigate',
    emptyLabel: 'No faculty are listed in your department.',
    columns: [NAME, RANK, TRACK, ADVANCEMENT_PREFERENCE, REVIEW_TYPE, STATUS, LAST_REVIEW],
    filters: FACULTY_FILTERS.filter((filter) => filter.type !== 'year' && filter.key !== 'department'),
  },
  'fet-teams': {
    title: 'Faculty Evaluation Teams (FET)',
    source: 'reviews',
    hasFet: true,
    rowMode: 'expand',
    columns: FET_TEAM_COLUMNS,
    filters: FET_TEAM_FILTERS,
  },
  'division-faculty': {
    title: 'Division faculty',
    subtitle: 'Click on a row to observe the progress of a Review or to create an Action Plan',
    source: 'faculty',
    allYears: true,
    hidesAdjuncts: true,
    rowMode: 'navigate',
    emptyLabel: 'No faculty are listed in your division.',
    columns: [
      NAME,
      RANK,
      DEPARTMENT,
      TRACK,
      ADVANCEMENT_PREFERENCE,
      REVIEW_TYPE,
      STATUS,
      LAST_REVIEW,
    ],
    filters: FACULTY_FILTERS.filter((filter) => filter.type !== 'year'),
  },
  'dean-needs-fet': {
    title: 'Faculty needing a FET', source: 'reviews', types: FET_REVIEW_TYPES, stage: 'needs-fet', allYears: true,
    layout: 'cards', emptyLabel: 'Every faculty member under review in your division has a FET team.',
    subtitle: 'Click a faculty member to create a FET for them, or click Create evaluation team to create a FET for any faculty member in your division.',
    columns: [NAME, UPCOMING_REVIEW_TYPE, FET_STATUS, DEPARTMENT, DIVISION, DEAN], filters: NEEDS_FET_FILTERS,
  },
  'review-queue': {
    title: 'Review Queue',
    source: 'reviews',
    rowMode: 'expand',
    columns: [NAME, RANK, DEPARTMENT, REVIEW_TYPE, LETTER, STATUS, DUE],
    filters: REVIEW_FILTERS,
  },
  'admin-dossiers': {
    title: 'Dossiers needing approval', source: 'reviews', types: FET_REVIEW_TYPES, needsApproval: true,
    layout: 'cards', cardActionLabel: 'Review dossier', hasFacultyRecord: true,
    emptyLabel: 'No submitted dossiers are waiting for Academic Affairs.',
    columns: [...DOSSIER_CARD_COLUMNS, FET_ASSIGNED], filters: CARD_FILTERS,
  },
  'admin-fet-teams': {
    title: 'Current FET teams', titleFor: { admin: 'Review Progress', division_dean: 'FET Teams' },
    source: 'reviews', types: FET_REVIEW_TYPES, hasFet: true, currentFet: true,
    layout: 'fet-groups', groupBy: 'progress', defaultSort: { key: 'fetStepDue', dir: 'asc' }, hasTableView: true,
    emptyTitle: 'No FET teams yet', emptyLabel: 'Faculty appear here once a FET team is assigned to them.',
    columns: FET_TEAM_COLUMNS, filters: ADMIN_FET_TEAM_FILTERS,
  },
  'admin-past-fet-teams': {
    title: 'Past FET teams', source: 'reviews', types: FET_REVIEW_TYPES, hasFet: true, pastFet: true, allYears: true,
    layout: 'fet-groups', groupBy: 'year', defaultSort: { key: 'name', dir: 'asc' }, hasTableView: true,
    emptyTitle: 'No past FET teams yet', emptyLabel: 'No reviews have reached a final decision yet.',
    columns: FET_TEAM_COLUMNS, filters: PAST_FET_TEAM_FILTERS,
  },
  'admin-faculty': {
    title: 'All faculty', source: 'faculty', allYears: true, rowMode: 'navigate', hasFacultyRecord: true, hidesAdjuncts: true,
    hidesNonFaculty: true,
    defaultSort: { key: 'due', dir: 'asc' },
    columns: [NARROW_NAME, BADGER_ID, RANK, WIDE_DIVISION, WIDE_DEPARTMENT, TRACK, SCHEDULED_REVIEW, STATUS_DOT, DUE_COUNTDOWN],
    filters: ALL_FACULTY_FILTERS,
  },
  'admin-needs-fet': {
    title: 'Faculty needing a FET', source: 'reviews', types: FET_REVIEW_TYPES, stage: 'needs-fet', allYears: true,
    layout: 'cards', emptyLabel: 'Every faculty member under review has a FET team.',
    subtitle: 'Select a name to edit their tenure record. Use Create evaluation team, or click anywhere else on a row in the table view, to set up their FET.',
    columns: [NAME, UPCOMING_REVIEW_TYPE, FET_STATUS, ADVANCEMENT, DEPARTMENT, DIVISION, DEAN], filters: ADMIN_NEEDS_FET_FILTERS,
  },
  'admin-needs-forwarding': {
    title: 'Packets needing forwarding to Provost', source: 'reviews', types: FET_REVIEW_TYPES, needsForwarding: true,
    layout: 'cards', cardActionLabel: 'Review packet', hasFacultyRecord: true,
    emptyLabel: 'No packets are waiting to be sent to the Provost.',
    columns: [NAME, REVIEW_TYPE, DUE, DEPARTMENT, DIVISION, FET_LEAD, AT_RECOMMENDATION], filters: CARD_FILTERS,
  },
  'admin-needs-mou': {
    title: 'Faculty needing an MOU/LOA', source: 'reviews', types: FET_REVIEW_TYPES, needsMou: true, hasFacultyRecord: true,
    layout: 'cards', isHeadingStacked: true, emptyLabel: 'Every faculty member under review has an MOU/LOA.',
    columns: DOSSIER_CARD_COLUMNS, filters: CARD_FILTERS,
  },
  'admin-needs-annual-evaluation': {
    title: 'Faculty needing Annual Evaluations', source: 'reviews', types: FET_REVIEW_TYPES, needsAnnualEvaluation: true, hasFacultyRecord: true,
    layout: 'cards', isHeadingStacked: true, emptyLabel: 'Every faculty member under review has an Annual Evaluation.',
    columns: DOSSIER_CARD_COLUMNS, filters: CARD_FILTERS,
  },
  'admin-action-plans': {
    title: 'Action plans for faculty in a current review', source: 'reviews', types: FET_REVIEW_TYPES, currentReview: true, hasFacultyRecord: true,
    layout: 'cards', isHeadingStacked: true, emptyLabel: 'No faculty are in a current review.',
    columns: [NAME, REVIEW_TYPE, DEPARTMENT, DIVISION, ACTION_PLAN_STATUS], filters: ACTION_PLAN_FILTERS,
  },
  // The chair's or dean's own faculty; they cannot add an action plan for themselves, so they are left out.
  'office-action-plans': {
    title: 'Action plans for faculty in a current review', source: 'reviews', types: FET_REVIEW_TYPES, currentReview: true,
    excludesSelf: true, layout: 'cards', isHeadingStacked: true, emptyLabel: 'No faculty you oversee are in a current review.',
    columns: [NAME, REVIEW_TYPE, DEPARTMENT, DIVISION, ACTION_PLAN_STATUS], filters: ACTION_PLAN_FILTERS,
  },
}

export const ROLE_TABLES = {
  department_chair: ['fet-letters', 'department-faculty'],
  division_dean: ['fet-teams', 'fet-letters', 'division-faculty'],
  atc: ['atc-current-packets', 'atc-completed-packets'],
  provost: ['provost-current-packets', 'provost-completed-packets'],
  president: ['president-current-packets', 'president-completed-packets'],
  board_of_trustees: ['review-queue'],
}
