import { viewerQuery } from './viewer-query.js'

export function docDownloadUrl(docId, viewer) {
  return `/api/docs/${docId}/download${viewerQuery(viewer)}`
}

export function docSharePointUrl(docId, viewer) {
  return `/api/docs/${docId}/sharepoint${viewerQuery(viewer)}`
}

export function reviewFolderSharePointUrl(reviewId, viewer) {
  return `/api/reviews/${encodeURIComponent(reviewId)}/dossier-folder/sharepoint${viewerQuery(viewer)}`
}

export function reviewFilesSharePointUrl(reviewId, viewer) {
  return `/api/reviews/${encodeURIComponent(reviewId)}/review-folder/sharepoint${viewerQuery(viewer)}`
}

export function reviewSectionSharePointUrl(reviewId, section, viewer) {
  return `/api/reviews/${encodeURIComponent(reviewId)}/review-folder/${encodeURIComponent(section)}/sharepoint${viewerQuery(viewer)}`
}
