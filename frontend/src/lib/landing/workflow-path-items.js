function toItem(step, activeId, onSelect, currentStepId, index) {
  const isAtCurrent = Boolean(currentStepId) && step.id === currentStepId
  const tone = step.tone || (isAtCurrent ? 'action' : '')
  const isIdle = tone === 'idle'

  return {
    ...step,
    number: step.number || index + 1,
    isAtCurrent,
    // A step that is already done is not the current step, even when it is the furthest one reached.
    isCurrent: isAtCurrent && tone !== 'done',
    isSelected: step.id === activeId,
    isDimmed: isIdle,
    tone: isIdle ? '' : tone,
    isStatic: !onSelect,
    onClick: onSelect
      ? function openStep() {
          onSelect(step.id)
        }
      : undefined,
  }
}

// Steps up to and including the current one; the arrows leading into them are drawn darker.
function markReached(items) {
  const currentIndex = items.findIndex(function isCurrentItem(item) {
    return item.isAtCurrent
  })

  return items.map(function markItem(item, index) {
    return { ...item, isReached: index <= currentIndex }
  })
}

export { markReached, toItem }
