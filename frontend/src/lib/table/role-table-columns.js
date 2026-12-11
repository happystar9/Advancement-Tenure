import { displayReviewType } from '../dossier/review-label.js'
import { atRecommendationLabel } from './at-recommendation-label.js'
import dossierStatus from './dossier-status.js'
import fetRoster from './fet-roster.js'
import { AA_STATUS } from '../review-status.js'

const NAME = { key: 'name', label: 'Faculty', isName: true }
// Busy tables give some of the name room back to columns that need it.
const NARROW_NAME = { ...NAME, headerClass: 'w-48' }
const BADGER_ID = { key: 'badgerId', label: 'Badger ID' }
const RANK = { key: 'rank', label: 'Rank' }
const DEPARTMENT = { key: 'department', label: 'Department' }
const DIVISION = { key: 'division', label: 'Division' }
// Fits words like "Communication" and "Mathematics" on one line; only for tables with room to give.
const WIDE_DEPARTMENT = { ...DEPARTMENT, headerClass: 'w-32' }
const WIDE_DIVISION = { ...DIVISION, headerClass: 'w-32' }
const TRACK = { key: 'track', label: 'Track' }
// Wide enough for "Advancement" on one line.
const REVIEW_TYPE = { key: 'reviewType', label: 'Review type', value: displayReviewType, headerClass: 'w-32' }
const UPCOMING_REVIEW_TYPE = { ...REVIEW_TYPE, label: 'Upcoming review type' }
const PACKET_REVIEW_TYPE = { ...REVIEW_TYPE, headerClass: 'w-28' }
const DEAN = { key: 'dean', label: 'Dean' }
const FET_STATUS = { key: 'fetStatus', label: 'Status' }

const ADVANCEMENT = { key: 'advancement', label: 'Advancement', cell: 'advancement' }
const ADVANCEMENT_PREFERENCE = { key: 'advancementPreference', label: 'Advancement preference' }

const LAST = { key: 'lastReview', label: 'Last', cell: 'date' }
// Holds the longest short due pill, such as "120 days overdue".
const DUE_PILL_WIDTH_CLASS = 'w-40'
// overdueKey names the row flag the server sets when that date is overdue.
const DUE = { key: 'due', label: 'Due', cell: 'deadline', headerClass: DUE_PILL_WIDTH_CLASS, overdueKey: 'isDueOverdue' }
const RESPONSE_DUE = { ...DUE, isDone: (row) => Boolean(row.isFinished || row.isAllResponsesIn) }
const STATUS = { key: 'status', label: 'Status' }
const AT_STATUS = { key: 'atStatus', label: 'A&T status' }
const STEP = { key: 'currentStep', label: 'Current step', cell: 'fet-step' }
const LETTER = { key: 'letter', label: 'Letter' }
const FET_LEAD = { key: 'fetLead', label: 'FET lead' }
const FET_TEAM = { key: 'fetTeam', label: 'FET members' }
const FET_ROSTER = {
  key: 'fetRoster',
  label: 'FET',
  cell: 'fet-roster',
  headerClass: 'w-44',
  value: (row) => fetRoster(row).map((person) => person.name).join(', ') || '—',
}
const AT_RECOMMENDATION = {
  key: 'atRecommendation',
  label: 'A&T recommendation',
  value: (row) => atRecommendationLabel(row) || '—',
}
const AT_RECOMMENDATION_WITH_LETTER = { ...AT_RECOMMENDATION, cell: 'at-recommendation', headerClass: 'w-32' }
const AT_LETTER = { key: 'atLetter', label: 'A&T Letter (optional)', cell: 'at-letter', isSortable: false, isCardWide: true }
// A blank choice is waiting on that person, not a Not Recommended.
function decisionLabel(isRecommended, hasChosen) {
  if (isRecommended) return 'Recommended'

  return hasChosen ? 'Not Recommended' : 'Not chosen yet'
}

const PROVOST_POSITION = {
  key: 'provostPosition',
  label: 'Provost recommendation',
  headerClass: 'w-32',
  value: (row) => decisionLabel(row.isProvostForward, row.hasProvostDecision),
}
const PRESIDENT_DECISION = {
  key: 'presidentDecision',
  label: 'President recommendation',
  headerClass: 'w-32',
  value: (row) => decisionLabel(row.isPresApprove, row.hasPresidentDecision),
}
const RESPONSE_STATUS = { key: 'status', label: 'Responses', cell: 'response-status' }
// Wide enough for "Advancement" on one line.
const SCHEDULED_REVIEW = {
  key: 'reviewType',
  label: 'Review',
  cell: 'scheduled-review',
  value: displayReviewType,
  headerClass: 'w-32',
}
const STATUS_DOT = { key: 'status', label: 'Status', cell: 'status-dot' }
// A dossier with Academic Affairs or approved has met its due date; a returned one has not.
function isDossierIn(row) {
  if (row.aaStatus === AA_STATUS.returned) {
    return false
  }

  return Boolean(row.dossierSubmittedAt) || row.aaStatus === AA_STATUS.pending || row.aaStatus === AA_STATUS.approved
}

const DUE_COUNTDOWN = { key: 'due', label: 'Due', cell: 'countdown', headerClass: DUE_PILL_WIDTH_CLASS }
const STEP_DUE = {
  key: 'fetStepDue',
  label: 'Step due',
  cell: 'step-due',
  isDone: (row) => Boolean(row.isFinished),
  overdueKey: 'isFetStepOverdue',
}
const REVIEW_DUE = {
  key: 'fetPacketDue',
  label: 'Packet due',
  cell: 'deadline',
  isDone: (row) => Boolean(row.isFetForward),
  overdueKey: 'isFetPacketOverdue',
}
const DOSSIER_DUE = {
  key: 'dossierDue',
  label: 'Dossier due date',
  cell: 'deadline',
  headerClass: DUE_PILL_WIDTH_CLASS,
  isDone: isDossierIn,
  overdueKey: 'isDossierOverdue',
}
const DOSSIER_STATUS = { key: 'dossierStatus', label: 'Dossier status', cell: 'dossier-status', value: dossierStatus }
const FET_ASSIGNED = {
  key: 'hasFetTeam',
  label: 'FET',
  cell: 'fet-assigned',
  value: (row) => row.hasFetTeam ? 'Assigned' : 'Not assigned',
}
const FET_TEAM_COLUMNS = [NAME, DEPARTMENT, REVIEW_TYPE, FET_LEAD, FET_TEAM, STEP, STEP_DUE, REVIEW_DUE]

export {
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
  DEAN,
  FET_STATUS,
  ADVANCEMENT,
  ADVANCEMENT_PREFERENCE,
  LAST,
  DUE,
  STATUS,
  AT_STATUS,
  STEP,
  LETTER,
  FET_LEAD,
  FET_TEAM,
  FET_ROSTER,
  AT_RECOMMENDATION,
  AT_RECOMMENDATION_WITH_LETTER,
  AT_LETTER,
  PROVOST_POSITION,
  PRESIDENT_DECISION,
  RESPONSE_STATUS,
  RESPONSE_DUE,
  SCHEDULED_REVIEW,
  STATUS_DOT,
  DUE_COUNTDOWN,
  STEP_DUE,
  REVIEW_DUE,
  DOSSIER_DUE,
  DOSSIER_STATUS,
  FET_ASSIGNED,
  FET_TEAM_COLUMNS,
}
