import { HOVER_CARD_CLASS } from '../card-styles.js'

const HIGHLIGHT_CLASS = 'border-badger-500 bg-orange-50 ring-2 ring-badger-200'
const PLAIN_CLASS = 'border-badger-100 bg-white'

function LearnButton({ title, text, badge = '', isHighlighted = false, isCompact = false, onClick, className = '' }) {
  const sizeClass = isCompact ? 'rounded-xl px-4 py-2.5' : 'rounded-2xl p-6'
  const toneClass = isHighlighted ? HIGHLIGHT_CLASS : PLAIN_CLASS

  return (
    <button type="button" onClick={onClick} className={`${HOVER_CARD_CLASS} ${sizeClass} ${toneClass} ${className}`}>
      <p className={`${isCompact ? 'text-sm' : 'text-xl'} font-semibold text-badger-800`}>{title}</p>
      {isCompact ? null : <p className="mt-2 text-sm text-gray-600">{text}</p>}
      {badge && !isCompact ? (
        <span className="mt-4 inline-block rounded-lg bg-orange-500 px-3 py-1 text-xs font-semibold text-white">
          {badge}
        </span>
      ) : null}
    </button>
  )
}

export default LearnButton
