const BASE_CLASS =
  'cursor-pointer whitespace-nowrap text-xs font-semibold underline-offset-2 hover:underline disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:no-underline'

const TONE_CLASS = {
  default: 'text-badger-600 hover:text-badger-800',
  danger: 'text-red-700 hover:text-red-800',
}

// The row's actions as plain buttons, so every choice is visible without opening a menu.
function InlineActions({ label, actions, isDisabled = false, shouldStopPropagation = false }) {
  const visibleActions = actions.filter(Boolean)

  if (visibleActions.length === 0) {
    return null
  }

  function stopIfIsolated(event) {
    if (shouldStopPropagation) {
      event.stopPropagation()
    }
  }

  function choose(event, action) {
    stopIfIsolated(event)
    action.onClick()
  }

  return (
    <div
      role="group"
      aria-label={label}
      className="flex shrink-0 items-center gap-3"
      onMouseDown={stopIfIsolated}
      onClick={stopIfIsolated}
    >
      {visibleActions.map((action) => (
        <button
          key={action.label}
          type="button"
          disabled={isDisabled || action.isDisabled}
          onClick={(event) => choose(event, action)}
          className={`${BASE_CLASS} ${TONE_CLASS[action.tone] ?? TONE_CLASS.default}`}
        >
          {action.label}
        </button>
      ))}
    </div>
  )
}

export default InlineActions
