function collectNode(node) {
  const folderIds = []
  const docIds = []

  function walkFolder(folder) {
    folderIds.push(folder.id)

    for (const item of folder.items ?? []) {
      docIds.push(item.id)
    }

    for (const child of folder.folders ?? []) {
      walkFolder(child)
    }
  }

  for (const item of node.items ?? []) {
    docIds.push(item.id)
  }

  for (const folder of node.folders ?? []) {
    walkFolder(folder)
  }

  return { folderIds, docIds }
}

function emptySelection() {
  return { folderIds: [], docIds: [] }
}

function hasId(list, id) {
  return list.includes(id)
}

function withoutIds(list, ids) {
  const skip = new Set(ids)

  return list.filter(function keep(id) {
    return !skip.has(id)
  })
}

function withIds(list, ids) {
  const next = list.slice()

  for (const id of ids) {
    if (!next.includes(id)) {
      next.push(id)
    }
  }

  return next
}

function isFolderChecked(folder, selection) {
  const nested = collectNode(folder)
  const childFolderIds = nested.folderIds.filter(function notSelf(id) {
    return id !== folder.id
  })

  if (childFolderIds.length === 0 && nested.docIds.length === 0) {
    return hasId(selection.folderIds, folder.id)
  }

  return hasId(selection.folderIds, folder.id)
    && childFolderIds.every(function selected(id) {
      return hasId(selection.folderIds, id)
    })
    && nested.docIds.every(function selected(id) {
      return hasId(selection.docIds, id)
    })
}

function isCategoryChecked(category, selection) {
  const contents = collectNode(category)

  if (contents.folderIds.length === 0 && contents.docIds.length === 0) {
    return false
  }

  return contents.folderIds.every(function selected(id) {
    return hasId(selection.folderIds, id)
  }) && contents.docIds.every(function selected(id) {
    return hasId(selection.docIds, id)
  })
}

function isFolderPartial(folder, selection) {
  if (isFolderChecked(folder, selection)) {
    return false
  }

  const nested = collectNode(folder)

  return nested.folderIds.some(function selected(id) {
    return id !== folder.id && hasId(selection.folderIds, id)
  }) || nested.docIds.some(function selected(id) {
    return hasId(selection.docIds, id)
  })
}

function isCategoryPartial(category, selection) {
  if (isCategoryChecked(category, selection)) {
    return false
  }

  const contents = collectNode(category)

  return contents.folderIds.some(function selected(id) {
    return hasId(selection.folderIds, id)
  }) || contents.docIds.some(function selected(id) {
    return hasId(selection.docIds, id)
  })
}

function toggleFolder(selection, folder) {
  const nested = collectNode(folder)

  if (isFolderChecked(folder, selection)) {
    return {
      folderIds: withoutIds(selection.folderIds, nested.folderIds),
      docIds: withoutIds(selection.docIds, nested.docIds),
    }
  }

  return {
    folderIds: withIds(selection.folderIds, nested.folderIds),
    docIds: withIds(selection.docIds, nested.docIds),
  }
}

function toggleDoc(selection, docId) {
  if (hasId(selection.docIds, docId)) {
    return { ...selection, docIds: withoutIds(selection.docIds, [docId]) }
  }

  return { ...selection, docIds: withIds(selection.docIds, [docId]) }
}

function toggleCategory(selection, category) {
  const contents = collectNode(category)

  if (isCategoryChecked(category, selection)) {
    return {
      folderIds: withoutIds(selection.folderIds, contents.folderIds),
      docIds: withoutIds(selection.docIds, contents.docIds),
    }
  }

  return {
    folderIds: withIds(selection.folderIds, contents.folderIds),
    docIds: withIds(selection.docIds, contents.docIds),
  }
}

function selectionPayload(categories, selection) {
  const categoryIds = []
  const folderIds = []
  const docIds = []

  for (const category of categories) {
    if (!category.hasContent || typeof category.id !== 'number') {
      continue
    }

    if (isCategoryChecked(category, selection)) {
      categoryIds.push(category.id)
      continue
    }

    addPartial(category, selection, folderIds, docIds)
  }

  return { categoryIds, folderIds, docIds }
}

function addPartial(category, selection, folderIds, docIds) {
  function walk(folder) {
    if (isFolderChecked(folder, selection)) {
      folderIds.push(folder.id)
      return
    }

    for (const child of folder.folders ?? []) {
      walk(child)
    }

    for (const item of folder.items ?? []) {
      if (hasId(selection.docIds, item.id)) {
        docIds.push(item.id)
      }
    }

    const childCount = (folder.folders ?? []).length + (folder.items ?? []).length

    if (childCount === 0 && hasId(selection.folderIds, folder.id)) {
      folderIds.push(folder.id)
    }
  }

  for (const folder of category.folders ?? []) {
    walk(folder)
  }

  for (const item of category.items ?? []) {
    if (hasId(selection.docIds, item.id)) {
      docIds.push(item.id)
    }
  }
}

function hasSelection(payload) {
  return payload.categoryIds.length > 0 || payload.folderIds.length > 0 || payload.docIds.length > 0
}

export {
  emptySelection,
  hasSelection,
  isCategoryChecked,
  isCategoryPartial,
  isFolderChecked,
  isFolderPartial,
  selectionPayload,
  toggleCategory,
  toggleDoc,
  toggleFolder,
}
