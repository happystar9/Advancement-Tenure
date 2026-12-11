import { useState } from 'react'

const CARD_VIEW_LIMIT = 8

function defaultView(rowCount) {
  return rowCount <= CARD_VIEW_LIMIT ? 'cards' : 'table'
}

// Picks cards or table once, from the first loaded row count; after that only the user changes it.
function useCardTableView(tableId, rowCount, hasLoaded) {
  const [choice, setChoice] = useState({ tableId: null, view: 'cards' })

  if (hasLoaded && choice.tableId !== tableId) {
    setChoice({ tableId, view: defaultView(rowCount) })
  }

  const view = choice.tableId === tableId ? choice.view : 'cards'

  function setView(next) {
    setChoice({ tableId, view: next })
  }

  return [view, setView]
}

export { defaultView }

export default useCardTableView
