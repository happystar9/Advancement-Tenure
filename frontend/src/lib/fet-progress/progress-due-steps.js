import { STEP_DUE_DATES } from '../admin/due-dates/step-due-dates.js'

// Workflow card id -> the due date steps an admin can move from that card.
const CARD_DUE_STEPS = {
  letter: ['letter'],
  packet: ['responses', 'packet'],
}

function hasDueSteps(cardId) {
  return Boolean(CARD_DUE_STEPS[cardId])
}

function stepDue(team, stepId) {
  return team.deadlines?.[STEP_DUE_DATES[stepId].deadline] ?? ''
}

function isStepExtended(team, stepId) {
  return Boolean(team.dueExtensions?.[STEP_DUE_DATES[stepId].deadline])
}

export { CARD_DUE_STEPS, hasDueSteps, isStepExtended, stepDue }
