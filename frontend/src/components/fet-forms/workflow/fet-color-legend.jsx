import InfoButton from '../../info-button.jsx'
import { STEP_TONE_CLASS } from '../../landing/review-flow-styles.js'

const LEGEND_ITEMS = [
  { id: 'action', detail: 'Blue = You need to do something', swatch: `border ${STEP_TONE_CLASS.action}` },
  { id: 'waiting', detail: 'Yellow = Waiting on someone else', swatch: `border ${STEP_TONE_CLASS.waiting}` },
  { id: 'done', detail: 'Green = Completed', swatch: `border ${STEP_TONE_CLASS.done}` },
  { id: 'idle', detail: 'White = Not started yet', swatch: `border ${STEP_TONE_CLASS.idle}` },
]

function FetColorLegend({ items = LEGEND_ITEMS }) {
  return (
    <div className="flex items-center gap-2">
      <p className="text-sm font-semibold text-badger-800">Legend</p>
      <InfoButton
        label="Step card colors"
        title="Step colors"
        legend={items}
        panelClassName="w-72"
        buttonClassName="cursor-pointer border-badger-200 bg-white text-badger-700 hover:bg-badger-50"
      />
    </div>
  )
}

export default FetColorLegend
