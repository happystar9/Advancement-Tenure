function ownObservationDrafts(observations, viewerFacultyId) {
  return observations.filter(
    (item) => item.status === 'draft' &&
      String(item.observerFacultyId) === String(viewerFacultyId),
  )
}

function initialObservationMode(observations, viewerFacultyId, canWrite) {
  const hasCreatedObservation = observations.some(
    (item) => String(item.observerFacultyId) === String(viewerFacultyId),
  )

  return canWrite && !hasCreatedObservation ? 'c1' : 'choose'
}

export { initialObservationMode, ownObservationDrafts }
