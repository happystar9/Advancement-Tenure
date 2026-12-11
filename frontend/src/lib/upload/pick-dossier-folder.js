import { fileWithRelativePath } from './file-drop-items.js'

function canPickDirectory() {
  return typeof window.showDirectoryPicker === 'function'
}

async function filesInDirectory(directory, prefix) {
  const files = []

  for await (const entry of directory.values()) {
    const relativePath = `${prefix}/${entry.name}`

    if (entry.kind === 'directory') {
      const nested = await filesInDirectory(entry, relativePath)
      files.push(...nested)
      continue
    }

    if (entry.kind === 'file') {
      const file = await entry.getFile()
      files.push(fileWithRelativePath(file, relativePath))
    }
  }

  return files
}

async function pickDirectoryFiles() {
  const directory = await window.showDirectoryPicker()

  return filesInDirectory(directory, directory.name)
}

export { canPickDirectory, pickDirectoryFiles }
