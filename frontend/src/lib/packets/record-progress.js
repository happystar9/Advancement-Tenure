// Turns "packets finished so far" into what the bulk decision dialog shows while it records.
function recordPercent(doneCount, total) {
  if (!total) {
    return 0
  }

  const clamped = Math.min(Math.max(doneCount, 0), total)

  return Math.round((clamped / total) * 100)
}

function recordingLabel(doneCount, total) {
  if (total <= 1) {
    return 'Recording...'
  }

  const current = Math.min(doneCount + 1, total)

  return `Recording ${current} of ${total}...`
}

export { recordingLabel, recordPercent }
