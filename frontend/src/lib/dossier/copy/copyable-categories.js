function copyRows(categories, copyCategories) {
  return (copyCategories ?? []).map(function toRow(entry) {
    const category = (categories ?? []).find(function sameName(item) {
      return item.name === entry.label
    }) ?? { id: entry.label, name: entry.label, items: [], folders: [] }
    const hasContent = (category.folders?.length ?? 0) > 0 || (category.items?.length ?? 0) > 0

    return {
      ...category,
      displayName: entry.displayName,
      hasContent,
      isSingleFile: Boolean(entry.isSingleFile),
    }
  })
}

export { copyRows }
