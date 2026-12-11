// These sections have no folders, so anything picked or dropped goes in as plain files.
function filesFrom(payload) {
  const folderFiles = (payload.folders ?? []).flatMap((folder) => folder.files ?? [])
  const single = payload.file ? [payload.file] : []

  return [...single, ...(payload.files ?? []), ...folderFiles]
}

function savedMessage(count) {
  return count === 1 ? 'File saved successfully.' : `${count} files saved successfully.`
}

export { filesFrom, savedMessage }
