import { STUDENT_EVALUATIONS_URL } from '../../lib/dossier/explorer/dossier-explorer-folders.js'
import stopRowToggle from '../../lib/dossier/explorer/stop-row-toggle.js'
import ExternalLinkIcon from '../icons/external-link-icon.jsx'

function StudentEvaluationsButton() {
  return (
    <a
      href={STUDENT_EVALUATIONS_URL}
      target="_blank"
      rel="noopener noreferrer"
      title="Opens the student evaluation system in a new tab"
      onClick={stopRowToggle}
      onMouseDown={stopRowToggle}
      className="inline-flex cursor-pointer items-center gap-1 rounded-lg border border-badger-200 bg-white px-2.5 py-1 text-[10px] font-semibold text-badger-700 hover:bg-badger-50"
    >
      View student evaluations
      <ExternalLinkIcon className="h-3 w-3 shrink-0" strokeWidth="2" />
    </a>
  )
}

export default StudentEvaluationsButton
