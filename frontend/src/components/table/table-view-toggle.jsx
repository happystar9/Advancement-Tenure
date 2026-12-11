import { SMALL_SECONDARY_BUTTON } from '../button-styles.js'

function TableViewToggle({ view, onChange, otherLabel = 'Card View' }) {
  const isTable = view === 'table'

  return (
    <button type="button" onClick={() => onChange(isTable ? 'cards' : 'table')} className={SMALL_SECONDARY_BUTTON}>
      {isTable ? otherLabel : 'Table View'}
    </button>
  )
}

export default TableViewToggle
