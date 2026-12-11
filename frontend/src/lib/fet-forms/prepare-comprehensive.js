import { COMPREHENSIVE_REVIEW_FORM_ID, COMPREHENSIVE_REVIEW_SAMPLES } from './review-sample-list.js'

function prepareComprehensiveSteps() {
  return [
    'Review the entire dossier and the submitted course observations.',
    'You might consider filling out your own comprehensive review offline, separately from the rest of the team.',
    'You might consider meeting with the team and combining your reviews into one comprehensive review in the next step.',
  ]
}

const PREPARE_COMPREHENSIVE = {
  title: 'Prepare for Comprehensive Review',
  summary:
    'The comprehensive review (Form D) is the team\'s evaluation of the candidate\'s teaching, professional development, and service, based on the dossier and the course observations. The whole FET writes one review together, and each member then acknowledges it.',
  steps: prepareComprehensiveSteps,
  sampleLabel: 'View example Comprehensive Review',
  sampleTitle: 'Comprehensive review samples',
  samples: COMPREHENSIVE_REVIEW_SAMPLES,
  formLabel: 'Download Comprehensive Review Form',
  formId: COMPREHENSIVE_REVIEW_FORM_ID,
  hasObservationsLink: true,
  nextStep: { id: 'comprehensive', label: 'Go to Comprehensive Review' },
}

export default PREPARE_COMPREHENSIVE
