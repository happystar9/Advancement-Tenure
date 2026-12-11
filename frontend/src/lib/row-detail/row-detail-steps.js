import { formStatusLabel, observationCaption } from '../fet-forms/shared/form-review-helpers.js'
import officeResponseChecks from '../fet-forms/page/office-response-checks.js'
import { needsAaReview } from '../admin/aa-upload/aa-review-status.js'
import { formatDate } from '../format-date.js'
import { AA_STATUS } from '../review-status.js'

const LETTER_STEP_ID = 'letter'
const EMPTY_CHECKS = { observation: [], comprehensive: [], letter: [] }

const CURRENT_TAB_FOR_STEP = {
  dossier: 'faculty',
  observation: 'observation',
  comprehensive: 'comprehensive',
  letter: LETTER_STEP_ID,
  responses: LETTER_STEP_ID,
  packet: 'packet',
  forwarded: '',
}

const AA_CAPTIONS = {
  [AA_STATUS.pending]: 'Waiting for approval',
  [AA_STATUS.approved]: 'Dossier approved',
  [AA_STATUS.returned]: 'Returned to faculty',
}

function currentTabFor(row, showPacket) {
  if (!row.fetStep) {
    return LETTER_STEP_ID
  }

  const tab = CURRENT_TAB_FOR_STEP[row.fetStep] ?? ''

  return tab === 'packet' && !showPacket ? LETTER_STEP_ID : tab
}

function dossierSubmittedLine(row) {
  return row.dossierSubmittedAt ? [`Dossier submitted ${formatDate(row.dossierSubmittedAt)}`] : ['Dossier not submitted']
}

function dossierReviewChecks(roster) {
  return (roster ?? []).map((member) => ({
    id: String(member.id),
    label: member.name || 'Member',
    isChecked: Boolean(member.dossierReviewedAt),
  }))
}

function facultyStep(row, isAdmin, roster) {
  const aaCaption = isAdmin && needsAaReview(row) ? AA_CAPTIONS[row.aaStatus] : ''

  return {
    id: 'faculty',
    title: 'Review Faculty Dossier',
    caption: aaCaption || 'Dossier',
    captionTone: row.aaStatus === AA_STATUS.approved && aaCaption ? 'positive' : 'muted',
    dues: dossierSubmittedLine(row),
    checks: dossierReviewChecks(roster),
    checkHeading: 'Reviewed dossier',
  }
}

// Dossier review runs alongside the other steps, so its color comes from its own checklist.
function dossierTone(step) {
  const isAllReviewed = step.checks.length > 0 && step.checks.every((check) => check.isChecked)

  return isAllReviewed ? 'done' : 'action'
}

// Later steps go in order: before the current one is done, the current one is in progress, the rest are not started.
function withTones(steps, row, currentId) {
  if (!row.fetStep) {
    return steps
  }

  const currentIndex = currentId ? steps.findIndex((step) => step.id === currentId) : steps.length

  return steps.map((step, index) => {
    if (step.id === 'faculty') {
      return { ...step, tone: dossierTone(step) }
    }

    if (index < currentIndex) {
      return { ...step, tone: 'done' }
    }

    return { ...step, tone: index === currentIndex ? 'action' : 'idle' }
  })
}

function reviewSteps({ row, isAdmin, showPacket, detail }) {
  const { observations, comprehensive, team, memberChecks, letterResponses, responsePeople } = detail
  const roster = team?.roster
  const observationCaptionText = observationCaption(observations.observations, roster)
  const checks = { ...EMPTY_CHECKS, ...memberChecks, packet: officeResponseChecks(letterResponses, responsePeople) }

  const steps = [
    facultyStep(row, isAdmin, roster),
    {
      id: 'observation',
      title: 'Course Observations',
      caption: observationCaptionText,
      captionTone: observationCaptionText !== 'None yet' ? 'positive' : 'muted',
      checks: checks.observation,
      checkHeading: 'Submitted Observation',
    },
    {
      id: 'comprehensive',
      title: 'Comprehensive Review',
      caption: formStatusLabel(comprehensive.record),
      captionTone: comprehensive.record?.status === 'submitted' ? 'positive' : 'muted',
      checks: checks.comprehensive,
      checkHeading: 'Acknowledged',
    },
    {
      id: 'letter',
      title: 'Letter of Recommendation',
      caption: 'Letter',
      checks: checks.letter,
      checkHeading: 'Acknowledged',
    },
    ...(showPacket
      ? [{
          id: 'packet',
          title: 'Final FET packet',
          caption: 'Submission',
          checks: checks.packet,
          checkHeading: 'Responded',
        }]
      : []),
  ]

  return withTones(steps, row, currentTabFor(row, showPacket))
}

function adminOpeningTab(row) {
  return row.fetStep ? currentTabFor(row, true) || 'faculty' : 'faculty'
}

// Observations, Form D, and the letter share the week-8 letter deadline.
const TAB_DEADLINE_KEYS = {
  observation: 'letterDue',
  comprehensive: 'letterDue',
  letter: 'letterDue',
  packet: 'packetDue',
}

function stepDueDate(row, tab) {
  return row.fetDeadlines?.[TAB_DEADLINE_KEYS[tab]] || row.due
}

// The server's overdue flag for the same date stepDueDate picks.
function isStepDueOverdue(row, tab) {
  const key = TAB_DEADLINE_KEYS[tab]

  if (row.fetDeadlines?.[key]) {
    return Boolean(row.fetDeadlineOverdue?.[key])
  }

  return Boolean(row.due && row.isDueOverdue)
}

export { adminOpeningTab, currentTabFor, isStepDueOverdue, reviewSteps, stepDueDate }
