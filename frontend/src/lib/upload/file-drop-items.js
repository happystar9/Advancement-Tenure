import selectionFromFiles from './selection-from-files.js'

function fileWithRelativePath(file, relativePath) {
  const next = new File([file], file.name, {
    type: file.type,
    lastModified: file.lastModified,
  })

  Object.defineProperty(next, 'webkitRelativePath', {
    configurable: true,
    value: relativePath,
  })

  return next
}

function readEntryBatch(reader) {
  return new Promise(function readBatch(resolve, reject) {
    reader.readEntries(resolve, reject)
  })
}

async function readAllEntries(reader) {
  const entries = []
  let batch = await readEntryBatch(reader)

  while (batch.length > 0) {
    entries.push(...batch)
    batch = await readEntryBatch(reader)
  }

  return entries
}

function readEntryFile(entry) {
  return new Promise(function readFile(resolve, reject) {
    entry.file(resolve, reject)
  })
}

async function collectDirectoryFiles(entry, files, prefix) {
  if (entry.isFile) {
    const file = await readEntryFile(entry)
    files.push(fileWithRelativePath(file, prefix ? `${prefix}/${file.name}` : file.name))
    return
  }

  if (!entry.isDirectory) {
    return
  }

  const childPrefix = prefix ? `${prefix}/${entry.name}` : entry.name
  const children = await readAllEntries(entry.createReader())

  for (const child of children) {
    await collectDirectoryFiles(child, files, childPrefix)
  }
}

// The browser clears dataTransfer once the drop handler yields, so every item is captured before any await.
function droppedItems(dataTransfer) {
  return Array.from(dataTransfer.items ?? [])
    .filter((item) => item.kind === 'file')
    .map((item) => ({ entry: item.webkitGetAsEntry?.() ?? null, file: item.getAsFile() }))
}

// Reads the drop synchronously, so call it from the drop handler before any await.
function hasDroppedFolder(dataTransfer) {
  return droppedItems(dataTransfer).some(({ entry }) => entry?.isDirectory)
}

async function collectDropped(dataTransfer) {
  const items = droppedItems(dataTransfer)
  const folders = []
  const files = []

  for (const { entry, file } of items) {
    if (entry?.isDirectory) {
      const folderFiles = []
      await collectDirectoryFiles(entry, folderFiles, '')
      folders.push({ name: entry.name, files: folderFiles })
      continue
    }

    if (file) {
      files.push(file)
    }
  }

  return { folders, files }
}

async function selectionFromDataTransfer(dataTransfer, multiple = false) {
  const { folders, files } = await collectDropped(dataTransfer)
  const folderFiles = folders.flatMap((folder) => folder.files)

  if (folderFiles.length > 0) {
    return { kind: 'disk-folder', files: folderFiles }
  }

  if (multiple && files.length > 0) {
    return { kind: 'files', files }
  }

  if (files[0]) {
    return { kind: 'file', file: files[0] }
  }

  return null
}

function selectionFromGroups(folders, files) {
  const nonEmptyFolders = folders.filter((folder) => folder.files.length > 0)

  if (nonEmptyFolders.length === 0) {
    return selectionFromFiles(files)
  }

  if (nonEmptyFolders.length === 1 && files.length === 0) {
    return selectionFromFiles(nonEmptyFolders[0].files, { isFolder: true })
  }

  return { kind: 'mixed', folders: nonEmptyFolders, files }
}

// Keeps every dropped folder and loose file, so a mix of both uploads together.
async function mixedSelectionFromDataTransfer(dataTransfer) {
  const { folders, files } = await collectDropped(dataTransfer)

  return selectionFromGroups(folders, files)
}

export { fileWithRelativePath, hasDroppedFolder, mixedSelectionFromDataTransfer, selectionFromDataTransfer }
