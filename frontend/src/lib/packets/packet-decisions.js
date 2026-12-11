// The Provost and President record their choice on the last step, the way A&T records its recommendation.
// Once A&T sends a packet on, both start at Recommend when A&T recommended it; when A&T did not,
// nothing is filled in and each of them chooses. While the packet is current they can switch
// between Recommend and Not recommend; a Provost Not recommend leaves the choice to the President.
// Once the review is final their choices lock.
// The server sends canRecord and hasFinalDecision on each packet row with the same rules it enforces when recording.
const FINAL_COPY = 'This review is final, so this decision can no longer be changed.'
const PRESIDENT_LOCK_NOTICE = 'a Don’t Recommend, or any choice on an interim review, makes the review final, '
  + 'and then it can no longer be changed. Otherwise you can switch this until the Board decides.'

const PACKET_DECISIONS = {
  provost: {
    stepTitle: 'Record Provost Position',
    heading: 'Provost position',
    agreeLabel: 'Recommend',
    disagreeLabel: "Don't Recommend",
    currentChoice: (row) => choiceFrom(row.isAtForward, row.isProvostForward, row.hasProvostDecision),
    canRecord: (row) => Boolean(row.canRecord),
    confirmNotice: 'you can switch this until the review is final.',
    waitingCopy: (row) => {
      if (!row.isAtForward) {
        return 'A&T has not sent this packet to the Provost yet.'
      }

      if (row.hasFinalDecision) {
        return FINAL_COPY
      }

      if (!row.isProvostForward && !row.hasProvostDecision) {
        return 'A&T did not recommend this packet, so nothing is filled in. Record the Provost’s position.'
      }

      return row.isProvostForward
        ? "Mark Don't Recommend to change it, and the President will then choose."
        : 'The President chooses whether to recommend. Switch back to Recommend to restore their default.'
    },
  },
  president: {
    stepTitle: 'Record President Recommendation',
    heading: 'President recommendation',
    agreeLabel: 'Recommend',
    disagreeLabel: "Don't Recommend",
    currentChoice: (row) => choiceFrom(row.isAtForward, row.isPresApprove, row.hasPresidentDecision),
    canRecord: (row) => Boolean(row.canRecord),
    confirmNotice: PRESIDENT_LOCK_NOTICE,
    waitingCopy: (row) => {
      if (!row.isAtForward) {
        return 'A&T has not sent this packet on yet.'
      }

      if (row.hasFinalDecision) {
        return FINAL_COPY
      }

      if (!row.isPresApprove && !row.hasPresidentDecision) {
        const who = row.hasAtRecommendation && !row.isAtRecommended ? 'A&T' : 'The Provost'

        return `${who} did not recommend this packet. Record the President’s recommendation.`
      }

      return 'You can switch this until the review is final.'
    },
  },
}

// 'default' and 'recommended' both mean Recommend; null means nobody has chosen and nothing is assumed.
function choiceFrom(isSent, isRecommended, hasChosen) {
  if (!isSent) {
    return null
  }

  if (isRecommended) {
    return hasChosen ? 'recommended' : 'default'
  }

  return hasChosen ? 'not-recommended' : null
}

const CHOICE_LABELS = {
  default: 'Recommended',
  recommended: 'Recommended',
  'not-recommended': 'Not recommended',
}

function currentChoiceFor(roleName, row) {
  return PACKET_DECISIONS[roleName]?.currentChoice(row) ?? null
}

export { CHOICE_LABELS, PACKET_DECISIONS, currentChoiceFor }
