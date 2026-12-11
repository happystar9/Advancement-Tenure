function selectionFromFiles(fileList, { isFolder = false } = {}) {
  const files = Array.from(fileList ?? [])

  if (files.length === 0) {
    return null
  }

  if (isFolder) {
    return { kind: 'disk-folder', files }
  }

  if (files.length === 1) {
    return { kind: 'file', file: files[0] }
  }

  return { kind: 'files', files }
}

export default selectionFromFiles
