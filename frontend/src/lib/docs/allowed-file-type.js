function isAllowedFileType(file, types) {
  const name = String(file?.name || '').toLowerCase()

  return (types ?? []).some((type) => name.endsWith(`.${String(type).replace(/^\./, '').toLowerCase()}`))
}

export { isAllowedFileType }
