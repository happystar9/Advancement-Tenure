import LandingPath from './landing-path.jsx'
import { markReached, toItem } from '../../lib/landing/workflow-path-items.js'

function withDownConnector(item) {
  return { ...item, hasDownConnector: true }
}

function pathRows(items, hasLargeArrows) {
  if (items.length <= 5) {
    return [{ id: 'steps', items, hasLargeArrows }]
  }

  const top = items.slice(0, 3)
  const lastTop = top[top.length - 1]

  // Large-arrow paths read left to right on both rows, joined by a line back to the left.
  if (hasLargeArrows) {
    return [
      { id: 'steps-top', hasLargeArrows, hasReturnConnector: true, items: top },
      { id: 'steps-bottom', hasLargeArrows, items: items.slice(3) },
    ]
  }

  return [
    {
      id: 'steps-top',
      hasLargeArrows,
      items: [...top.slice(0, -1), withDownConnector(lastTop)],
    },
    {
      id: 'steps-bottom',
      items: items.slice(3),
      direction: 'left',
      hasLargeArrows,
    },
  ]
}

function WorkflowPath({ steps, activeId, onSelect, currentStepId = '', hasLargeArrows = false, className = 'mt-6' }) {
  const items = steps.map(function markSelected(step, index) {
    return toItem(step, activeId, onSelect, currentStepId, index)
  })

  const pathItems = hasLargeArrows ? markReached(items) : items

  return (
    <nav aria-label="Review steps" className={className}>
      <LandingPath frameClass="w-full" rows={pathRows(pathItems, hasLargeArrows)} />
    </nav>
  )
}

export default WorkflowPath
