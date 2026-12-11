import { useState } from 'react'

function useReviewSelection(visibleIds) {
  const [selected, setSelected] = useState(() => new Set())
  const selectedVisible = visibleIds.filter((id) => selected.has(id))

  function toggle(id) {
    setSelected((current) => {
      const next = new Set(current)

      if (next.has(id)) {
        next.delete(id)
      } else {
        next.add(id)
      }

      return next
    })
  }

  function setAllVisible(isChecked) {
    setSelected((current) => {
      const next = new Set(current)

      for (const id of visibleIds) {
        if (isChecked) {
          next.add(id)
        } else {
          next.delete(id)
        }
      }

      return next
    })
  }

  function clear() {
    setSelected(new Set())
  }

  return {
    isSelected: (id) => selected.has(id),
    selectedVisible,
    isAllVisible: visibleIds.length > 0 && selectedVisible.length === visibleIds.length,
    isSomeVisible: selectedVisible.length > 0 && selectedVisible.length < visibleIds.length,
    toggle,
    setAllVisible,
    clear,
  }
}

export default useReviewSelection
