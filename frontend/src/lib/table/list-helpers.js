function matchesAnyText(values, search) {
  const needle = String(search ?? '').trim().toLowerCase()

  if (!needle) {
    return true
  }

  return values.some((value) => String(value ?? '').toLowerCase().includes(needle))
}

function cycleSort(currentKey, currentDir, key) {
  if (currentKey !== key) {
    return { key, dir: 'asc' }
  }

  if (currentDir === 'asc') {
    return { key, dir: 'desc' }
  }

  return null
}

export { cycleSort, matchesAnyText }
