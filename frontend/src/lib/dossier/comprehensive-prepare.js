const COMPREHENSIVE_PREPARE = 'comprehensive'

const COMPREHENSIVE_PREPARE_NOTICE =
  'It is recommended that you review the entire Dossier before creating a Comprehensive Review.'

function isComprehensivePrepare(value) {
  return value === COMPREHENSIVE_PREPARE
}

export {
  COMPREHENSIVE_PREPARE,
  COMPREHENSIVE_PREPARE_NOTICE,
  isComprehensivePrepare,
}
