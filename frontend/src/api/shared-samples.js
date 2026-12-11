export function reviewSampleUrl(reviewId, sampleId) {
  return `/api/reviews/${reviewId}/samples/${sampleId}/sharepoint`
}

export function dossierSampleUrl(sampleId) {
  return `/api/samples/${sampleId}/sharepoint`
}
