import { COMPREHENSIVE_PREPARE } from '../dossier/comprehensive-prepare.js'
import { OBSERVATION_PREPARE } from '../dossier/observation-prepare.js'

const REVIEW_STEPS_LABEL = 'Back to review steps'

const PREPARE_RETURNS = {
  [OBSERVATION_PREPARE]: {
    view: 'faculty',
    label: 'Back to Prepare for Course Observations',
  },
  [COMPREHENSIVE_PREPARE]: {
    view: 'prepare-comprehensive',
    label: 'Back to Prepare for Comprehensive Review',
  },
}

function prepareReturn(searchParams) {
  const params = new URLSearchParams(searchParams)
  const target = PREPARE_RETURNS[params.get('prepare')]

  params.delete('view')
  params.delete('prepare')

  if (target) {
    params.set('view', target.view)
  }

  return { params, label: target?.label ?? REVIEW_STEPS_LABEL }
}

export { REVIEW_STEPS_LABEL }
export default prepareReturn
