function uploadPayload(selection, categoryId, folderId) {
  if (selection.kind === 'mixed') {
    return {
      kind: 'mixed',
      categoryId,
      folderId,
      folders: selection.folders,
      files: selection.files,
    }
  }

  if (selection.kind === 'disk-folder') {
    return {
      kind: 'disk-folder',
      categoryId,
      parentFolderId: folderId,
      files: selection.files,
    }
  }

  if (selection.kind === 'files') {
    return {
      kind: 'files',
      categoryId,
      folderId,
      files: selection.files,
    }
  }

  return {
    kind: 'file',
    categoryId,
    folderId,
    file: selection.file,
  }
}

export default uploadPayload
