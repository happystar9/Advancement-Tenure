function listFiltersFrom(searchParams, keys) {
  const filters = {}

  for (const key of keys) {
    const value = searchParams.get(key)

    if (value) {
      filters[key] = value
    }
  }

  return filters
}

export { listFiltersFrom }
