import { useEffect, useState } from 'react'
import { REVIEW_SECTIONS } from '../../../lib/fet-forms/shared/form-data.js'
import { reviewCriterionId } from '../../../lib/fet-forms/forms/online-form-state.js'

const VISIBLE_THRESHOLDS = [0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1]
const STICKY_OFFSET = '-112px 0px 0px 0px'

function criterionNodes() {
  return REVIEW_SECTIONS.flatMap((section) =>
    section.items.map((_, index) => document.getElementById(reviewCriterionId(section.id, index))),
  ).filter(Boolean)
}

function mostVisibleId(nodes, ratios) {
  let bestId = ''
  let bestRatio = 0
  let bestTop = Infinity

  for (const node of nodes) {
    const ratio = ratios.get(node.id) || 0

    if (ratio <= 0) continue

    const top = node.getBoundingClientRect().top

    if (ratio > bestRatio || (ratio === bestRatio && top < bestTop)) {
      bestId = node.id
      bestRatio = ratio
      bestTop = top
    }
  }

  return bestId
}

function useActiveReviewCriterion() {
  const [activeId, setActiveId] = useState('')

  useEffect(() => {
    const nodes = criterionNodes()

    if (nodes.length === 0) return undefined

    const ratios = new Map()
    let observer

    try {
      observer = new IntersectionObserver(
        (entries) => {
          for (const entry of entries) {
            ratios.set(entry.target.id, entry.intersectionRatio)
          }

          const nextId = mostVisibleId(nodes, ratios)

          if (nextId) setActiveId(nextId)
        },
        {
          threshold: VISIBLE_THRESHOLDS,
          rootMargin: STICKY_OFFSET,
        },
      )
    } catch {
      return undefined
    }

    for (const node of nodes) {
      observer.observe(node)
    }

    return () => observer.disconnect()
  }, [])

  return activeId
}

export default useActiveReviewCriterion
