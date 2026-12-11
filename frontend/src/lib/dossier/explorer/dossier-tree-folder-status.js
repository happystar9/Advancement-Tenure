function pluralLabel(count, noun) {
  return `${count} ${noun}${count === 1 ? '' : 's'}`
}

function contentsLabel(items, fileCount) {
  const reviewCount = (items ?? []).filter(function isAnnualReview(item) {
    return item.source === 'annual-review'
  }).length
  const docCount = Math.max(fileCount - reviewCount, 0)

  if (reviewCount > 0 && docCount === 0) {
    return pluralLabel(reviewCount, 'review')
  }

  if (reviewCount > 0) {
    return pluralLabel(fileCount, 'item')
  }

  return pluralLabel(fileCount, 'file')
}

function countStatus(fileCount, requirement, label) {
  if (fileCount > 0) {
    return {
      label: label || pluralLabel(fileCount, 'file'),
      tone: 'success',
    }
  }

  if (requirement === 'required') {
    return { label: 'Missing', tone: 'required' }
  }

  return null
}

function folderStatus(fileCount, requirement, shouldWarnWhenEmpty) {
  if (requirement === 'required') {
    return fileCount > 0
      ? { label: 'Present', tone: 'success' }
      : { label: 'Missing', tone: 'required' }
  }

  if (requirement === 'encouraged') {
    return {
      label: 'Encouraged',
      tone: fileCount > 0 ? 'success' : 'neutral',
    }
  }

  if (fileCount > 0) {
    return { label: 'Started', tone: 'success' }
  }

  return {
    label: 'Empty',
    tone: shouldWarnWhenEmpty ? 'empty' : 'neutral',
  }
}

export { contentsLabel, countStatus, folderStatus }
