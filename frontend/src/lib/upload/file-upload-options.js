function flattenFolderOptions(folders, prefix = '') {
  const options = []

  for (const folder of folders ?? []) {
    const label = prefix ? `${prefix} / ${folder.name}` : folder.name
    options.push({ id: folder.id, label })
    options.push(...flattenFolderOptions(folder.folders, label))
  }

  return options
}

function normalizedTypes(allowedTypes) {
  return (allowedTypes ?? [])
    .map(function toType(type) {
      return String(type || '')
        .trim()
        .replace(/^\./, '')
        .toLowerCase()
    })
    .filter(Boolean)
}

function acceptFromTypes(allowedTypes) {
  return normalizedTypes(allowedTypes)
    .map(function toAccept(type) {
      return `.${type}`
    })
    .join(',')
}

function allowedTypesLabel(allowedTypes) {
  const labels = normalizedTypes(allowedTypes).map(function toLabel(type) {
    return type.toUpperCase()
  })

  if (labels.length === 0) {
    return ''
  }

  if (labels.length === 1) {
    return `${labels[0]} only`
  }

  return `Allowed: ${labels.join(', ')}`
}

function requireUploadFile(payload, message = 'Choose a file to upload.') {
  if (payload?.kind === 'file' && payload.file) {
    return payload.file
  }

  throw new Error(message)
}

export { flattenFolderOptions, acceptFromTypes, allowedTypesLabel, requireUploadFile }
