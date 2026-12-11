import { CHOICE_LABELS } from '../../lib/packets/packet-decisions.js'
import { SMALL_PRIMARY_BUTTON, SMALL_SECONDARY_BUTTON } from '../button-styles.js'
import Pill from '../pill.jsx'

// Rows open the packet when clicked, so controls inside a row keep their clicks to themselves.
function stopRowClick(event) {
  event.stopPropagation()
}

function SelectCell({ row, selection, isDisabled }) {
  return (
    <span className="flex" onClick={stopRowClick}>
      <input
        type="checkbox"
        aria-label={`Select ${row.name}`}
        className="cursor-pointer accent-orange-600 disabled:cursor-not-allowed"
        checked={selection.isSelected(row.id)}
        disabled={isDisabled}
        onChange={() => selection.toggle(row.id)}
      />
    </span>
  )
}

function ChoicePill({ choice }) {
  const tone = choice === 'not-recommended' ? 'red' : 'green'

  return <Pill tone={tone} size="md" className="whitespace-nowrap">{CHOICE_LABELS[choice]}</Pill>
}

// With a standing choice, the cell shows it and offers only the switch to the other one.
function DecisionCell({ row, choice = null, isDisabled, onChoose }) {
  const isRecommended = choice === 'default' || choice === 'recommended'

  return (
    <span className="flex flex-wrap items-center gap-1.5" onClick={stopRowClick}>
      {choice ? <ChoicePill choice={choice} /> : null}
      {isRecommended ? null : (
        <button type="button" disabled={isDisabled} onClick={() => onChoose([row.id], true)} className={SMALL_PRIMARY_BUTTON}>
          Recommend
        </button>
      )}
      {choice === 'not-recommended' ? null : (
        <button type="button" disabled={isDisabled} onClick={() => onChoose([row.id], false)} className={SMALL_SECONDARY_BUTTON}>
          Not recommend
        </button>
      )}
    </span>
  )
}

export { DecisionCell, SelectCell }
