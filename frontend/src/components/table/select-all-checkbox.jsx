import { useEffect, useRef } from 'react'

// Sits in a table's column header; shows a dash when only some of the shown rows are selected.
function SelectAllCheckbox({ selection, visibleCount }) {
  const boxRef = useRef(null)

  useEffect(() => {
    if (boxRef.current) {
      boxRef.current.indeterminate = selection.isSomeVisible
    }
  }, [selection.isSomeVisible])

  return (
    <input
      ref={boxRef}
      type="checkbox"
      aria-label={`Select all ${visibleCount} shown`}
      title={`Select all ${visibleCount} shown`}
      className="cursor-pointer accent-orange-600 disabled:cursor-not-allowed"
      checked={selection.isAllVisible}
      disabled={visibleCount === 0}
      onChange={(event) => selection.setAllVisible(event.target.checked)}
    />
  )
}

export default SelectAllCheckbox
