import { useCallback, useState } from 'react'

function clickPoint(event) {
  if (event && (event.clientX || event.clientY)) {
    return { x: event.clientX, y: event.clientY }
  }

  const box = event?.currentTarget?.getBoundingClientRect?.()

  return box ? { x: box.left + 16, y: box.bottom } : { x: 16, y: 16 }
}

// Clicking a row opens a small menu of choices at the click point, or runs the only choice straight away
// unless shouldAlwaysShowMenu is set.
function useRowChooser(getRowChoices, onRowNavigate, { shouldAlwaysShowMenu = false } = {}) {
  const [chooser, setChooser] = useState(null)
  const closeChooser = useCallback(() => setChooser(null), [])

  if (!getRowChoices) {
    return { chooser: null, closeChooser, openRow: onRowNavigate }
  }

  function openRow(row, event) {
    const choices = getRowChoices(row)

    if (choices.length === 0) {
      onRowNavigate?.(row, event)
      return
    }

    if (choices.length === 1 && !shouldAlwaysShowMenu) {
      choices[0].onClick(row)
      return
    }

    setChooser({ row, choices, ...clickPoint(event) })
  }

  return { chooser, closeChooser, openRow }
}

export default useRowChooser
