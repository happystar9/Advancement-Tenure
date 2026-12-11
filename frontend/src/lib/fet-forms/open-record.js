function openRecord(record, onView, onViewFile) {
  if (record.source === 'file' && record.docId) {
    onViewFile(record.docId)
    return
  }

  onView(record)
}

export { openRecord }
