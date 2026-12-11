import SectionTitleHeader from '../section-title-header.jsx'
import { PRIMARY_BUTTON } from '../../button-styles.js'

export const LETTER_INFO =
  'The FET recommendation letter will go to the Dean, Department Chair, and the candidate. The lead usually writes it from team input, using specifics from the dossier, Form D, and course observations. Share the preliminary letter with the candidate, chair, and dean along with Form D and observations. Cover the review charge; ratings for teaching, professional development, and service; a summary and recommendation; and signatures of all FET members. If a member disagrees, they may file a letter of dissent; everyone still signs the final letter.'

const LETTER_INFO_BUTTON = {
  label: 'About letter of recommendation',
  title: 'Letter of recommendation',
  text: LETTER_INFO,
}

function LetterHeader({
  dueDate,
  isDueOverdue = false,
  isDone = false,
  showTitle = true,
  canUpload = false,
  isWorking = false,
  onUpload,
  action = null,
}) {
  const actions = canUpload || action ? (
    <div className="flex flex-wrap items-start justify-end gap-3">
      {canUpload ? (
        <button
          type="button"
          onClick={onUpload}
          disabled={isWorking}
          className={PRIMARY_BUTTON}
        >
          Upload letter of recommendation
        </button>
      ) : null}
      {action}
    </div>
  ) : null

  return (
    <SectionTitleHeader
      title="Letter of Recommendation"
      info={LETTER_INFO_BUTTON}
      dueDate={dueDate}
      isDueOverdue={isDueOverdue}
      isDone={isDone}
      showTitle={showTitle}
      actions={actions}
      as="h1"
    />
  )
}

export default LetterHeader
