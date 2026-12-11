import { AA_STATUS } from '../review-status.js'

const WAITING_ON_AA = { caption: 'Waiting on Academic Affairs', captionTone: 'muted' }

function dossierStepCaption(team) {
  if (!team) {
    return {}
  }

  if (team.aaStatus === AA_STATUS.pending) {
    return WAITING_ON_AA
  }

  const percent = team.dossierPercent

  if (typeof percent !== 'number') {
    return {}
  }

  return {
    caption: `Dossier ${percent}% complete`,
    captionTone: percent === 100 ? 'positive' : 'muted',
  }
}

export { dossierStepCaption }
