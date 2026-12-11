import { useState } from 'react'

// Person tabs opened from a list: each row opens once, and closing the active one returns to the list.
function useDetailTabs(onDetailStateChange) {
  const [detailTabs, setDetailTabs] = useState([])
  const [activeDetailId, setActiveDetailId] = useState(null)

  function openDetailTab(row) {
    setDetailTabs((current) => {
      const exists = current.some((tab) => tab.id === row.id)
      if (exists) return current
      return [...current, row]
    })

    setActiveDetailId(row.id)
    onDetailStateChange?.(true)
  }

  function changeDetail(id) {
    setActiveDetailId(id)
    onDetailStateChange?.(id !== null)
  }

  function closeDetailTab(id) {
    setDetailTabs((current) => current.filter((tab) => tab.id !== id))
    setActiveDetailId((current) => {
      const next = current === id ? null : current

      if (next === null) {
        onDetailStateChange?.(false)
      }

      return next
    })
  }

  return { detailTabs, activeDetailId, setActiveDetailId, openDetailTab, changeDetail, closeDetailTab }
}

export default useDetailTabs
