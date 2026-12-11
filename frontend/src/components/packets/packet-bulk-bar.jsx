import { SMALL_PRIMARY_BUTTON, SMALL_SECONDARY_BUTTON } from '../button-styles.js'

// Toolbar buttons that record the same choice for every selected packet.
// Without hasRecommend only Not recommend is offered, for packets already recommended by default.
function PacketBulkBar({ selection, isBusy, hasRecommend = true, onChoose }) {
  const count = selection.selectedVisible.length
  const isDisabled = count === 0 || isBusy

  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="whitespace-nowrap text-xs font-semibold text-badger-800">{count} selected</span>
      {hasRecommend ? (
        <button type="button" disabled={isDisabled} onClick={() => onChoose(selection.selectedVisible, true)} className={SMALL_PRIMARY_BUTTON}>
          Recommend selected
        </button>
      ) : null}
      <button type="button" disabled={isDisabled} onClick={() => onChoose(selection.selectedVisible, false)} className={SMALL_SECONDARY_BUTTON}>
        Not recommend selected
      </button>
    </div>
  )
}

export default PacketBulkBar
