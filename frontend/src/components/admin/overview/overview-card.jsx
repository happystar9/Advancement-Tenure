import { FET_TILE_TONE_CLASS, HOVER_CARD_CLASS } from '../../card-styles.js'

const BUTTON_CLASS = `${HOVER_CARD_CLASS} group relative h-full rounded-2xl p-6 duration-200`

const PLAIN_TONE_CLASS = 'border-badger-100 bg-white'

const ACTION_CLASS =
  'mt-4 inline-flex rounded-lg bg-badger-700 px-3 py-1.5 text-xs font-semibold text-white group-hover:bg-badger-800'

function OverviewCard({ title, text, count, actionLabel, isHighlighted = false, onClick, children }) {
  const hasCount = typeof count === 'number'
  const toneClass = isHighlighted ? FET_TILE_TONE_CLASS : PLAIN_TONE_CLASS

  return (
    <button type="button" onClick={onClick} className={`${BUTTON_CLASS} ${toneClass}`}>
      {hasCount ? (
        <span className="absolute top-5 right-6 text-3xl font-bold leading-none text-badger-800">
          {count}
        </span>
      ) : null}
      <p className={`text-xl font-semibold text-badger-800 ${hasCount ? 'pr-10' : ''}`}>{title}</p>
      {text ? <p className="mt-2 text-sm text-gray-600">{text}</p> : null}
      {children}
      {actionLabel ? <span className={ACTION_CLASS}>{actionLabel}</span> : null}
    </button>
  )
}

export default OverviewCard
