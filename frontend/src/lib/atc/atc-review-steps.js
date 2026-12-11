import officeResponseChecks from '../fet-forms/page/office-response-checks.js'
import { atRecommendationLabel } from '../table/at-recommendation-label.js'
import { CHOICE_LABELS, PACKET_DECISIONS } from '../packets/packet-decisions.js'

const EMPTY_CHECKS = { observation: [], comprehensive: [], letter: [] }

function isAllChecked(checks) {
  return checks.length > 0 && checks.every((check) => check.isChecked)
}

function dossierStep(roster) {
  const checks = (roster ?? []).map((member) => ({
    id: String(member.id),
    label: member.name || 'Member',
    isChecked: Boolean(member.dossierReviewedAt),
  }))

  return {
    id: 'dossier',
    title: 'Review Faculty Dossier',
    caption: 'Dossier',
    checks,
    checkHeading: 'FET reviewed dossier',
    tone: 'done',
  }
}

// A&T only adds its optional letter; the step is done once an admin sends the packet on.
function atcLetterStep(row) {
  if (row.isAtForward) {
    return { id: 'decision', title: 'A&T Letter (optional)', caption: 'Sent to Provost', tone: 'done' }
  }

  if (row.isEndedEarly) {
    return { id: 'decision', title: 'A&T Letter (optional)', caption: 'Review ended early', tone: 'done' }
  }

  return {
    id: 'decision',
    title: 'A&T Letter (optional)',
    caption: row.hasAtLetter ? 'Letter added' : 'No letter yet',
    tone: 'action',
  }
}

function decisionStep(row, roleName) {
  const config = PACKET_DECISIONS[roleName]

  if (!config) {
    return atcLetterStep(row)
  }

  const caption = CHOICE_LABELS[config.currentChoice(row)] ?? ''

  return {
    id: 'decision',
    title: config.stepTitle,
    caption: caption || 'Not recorded',
    tone: caption ? 'done' : 'action',
  }
}

// The Provost and President read A&T's recommendation and letter before recording their own.
function atcRecommendationStep(row) {
  const recorded = atRecommendationLabel(row)

  return {
    id: 'atc-recommendation',
    title: 'Advancement & Tenure Committee Recommendation',
    caption: recorded ? `Recorded: ${recorded}` : 'Not recorded',
    tone: recorded ? 'done' : '',
  }
}

// Before sending, the admin reads the optional A&T letter.
function atcLetterReviewStep(row) {
  return {
    id: 'atc-recommendation',
    title: 'A&T Letter',
    caption: row.hasAtLetter ? 'Letter added' : 'No letter',
    tone: row.hasAtLetter ? 'done' : '',
  }
}

// Admins record the A&T committee's recommendation and send the packet to the Provost in one step.
function forwardStep(row) {
  const recorded = atRecommendationLabel(row)

  return {
    id: 'forward',
    title: 'Record A&T Recommendation and Forward to Provost',
    caption: row.isAtForward ? `Sent: ${recorded}` : 'Not sent',
    tone: row.isAtForward ? 'done' : 'action',
  }
}

function packetSteps(row, detail) {
  const { comprehensive, team, memberChecks, letterResponses, responsePeople } = detail
  const roster = team?.roster
  const checks = { ...EMPTY_CHECKS, ...memberChecks, packet: officeResponseChecks(letterResponses, responsePeople) }

  return [
    dossierStep(roster),
    {
      id: 'forms',
      title: 'Comprehensive Review and Course Observations',
      checks: checks.comprehensive,
      checkHeading: 'Acknowledged Form D',
      tone: comprehensive.record?.status === 'submitted' ? 'done' : '',
    },
    {
      id: 'letter',
      title: 'Letter of Recommendation and Responses',
      checks: checks.letter,
      checkHeading: 'Acknowledged',
      tone: row.isLetterComplete && isAllChecked(checks.packet) ? 'done' : '',
    },
  ]
}

function atcReviewSteps({ row, detail }) {
  const atcSteps = PACKET_DECISIONS[detail.roleName] ? [atcRecommendationStep(row)] : []

  return [...packetSteps(row, detail), ...atcSteps, decisionStep(row, detail.roleName)]
}

function adminForwardSteps({ row, detail }) {
  return [...packetSteps(row, detail), atcLetterReviewStep(row), forwardStep(row)]
}

// The packet opens on the first step that still has work left, or the last step once everything is done.
function currentAtcStep(steps) {
  const openStep = steps.find((step) => step.tone !== 'done')

  return (openStep ?? steps[steps.length - 1]).id
}

export { adminForwardSteps, atcReviewSteps, currentAtcStep }
