import { request } from './request.js'

export async function fetchDossier(facultyId) {
  return request(`/api/dossiers/${facultyId}`, { fallback: 'Failed to load dossier' })
}

export async function fetchPastDossiers(facultyId) {
  return request(`/api/dossiers/${facultyId}/past`, { fallback: 'Failed to load past dossiers' })
}

export async function fetchPastDossier(facultyId, dossierId) {
  return request(`/api/dossiers/${facultyId}/past/${dossierId}`, {
    fallback: 'Failed to load past dossier',
  })
}

export async function copyFromPastDossier(facultyId, payload, viewer) {
  return request(`/api/dossiers/${facultyId}/copy`, {
    method: 'POST',
    viewer,
    json: {
      sourceDossierId: payload.sourceDossierId,
      categoryIds: payload.categoryIds ?? [],
      folderIds: payload.folderIds ?? [],
      docIds: payload.docIds ?? [],
    },
    fallback: 'Could not copy into the current dossier',
  })
}

export async function previewDossierCopy(facultyId, payload, viewer) {
  return request(`/api/dossiers/${facultyId}/copy/preview`, {
    method: 'POST',
    viewer,
    json: {
      sourceDossierId: payload.sourceDossierId,
      categoryIds: payload.categoryIds ?? [],
      folderIds: payload.folderIds ?? [],
      docIds: payload.docIds ?? [],
    },
    fallback: 'Could not preview the copy',
  })
}

export async function chooseDossierCycle(facultyId, choice, viewer) {
  return request(`/api/dossiers/${facultyId}/cycle`, {
    method: 'POST',
    viewer,
    json: { choice },
    fallback: 'Could not start this dossier',
  })
}

function fileTimestamp(file) {
  if (!file?.lastModified) {
    return ''
  }

  return String(file.lastModified)
}

export async function submitDossier(facultyId, viewer) {
  return request(`/api/dossiers/${facultyId}/submit`, {
    method: 'POST',
    viewer,
    fallback: 'Failed to submit dossier',
  })
}

function appendDossierFields(body, { categoryId, folderId }) {
  body.append('categoryId', String(categoryId))

  if (folderId) {
    body.append('folderId', String(folderId))
  }
}

function buildFilesBody(files) {
  const body = new FormData()

  for (const item of files) {
    if (item) {
      body.append('file', item)
      body.append('fileModifiedAt', fileTimestamp(item))
    }
  }

  return body
}

export async function addDossierDoc(facultyId, { file, files, categoryId, folderId }, viewer) {
  const body = buildFilesBody(files?.length ? files : [file])

  appendDossierFields(body, { categoryId, folderId })

  return request(`/api/dossiers/${facultyId}/docs`, {
    method: 'POST',
    viewer,
    body,
    fallback: 'Failed to add dossier document',
  })
}

export async function uploadAcademicAffairsDocs(facultyId, sectionPath, files, viewer) {
  return request(`/api/dossiers/${facultyId}/${sectionPath}`, {
    method: 'POST',
    viewer,
    body: buildFilesBody(files),
    fallback: 'Failed to upload files',
  })
}

export async function deleteDossierDoc(facultyId, docId, viewer) {
  await request(`/api/dossiers/${facultyId}/docs/${docId}`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to delete dossier document',
  })
}

export async function deleteDossierFolder(facultyId, folderId, viewer) {
  await request(`/api/dossiers/${facultyId}/folders/${folderId}`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to delete dossier folder',
  })
}

export async function createDossierFolder(facultyId, { categoryId, parentFolderId, name }, viewer) {
  return request(`/api/dossiers/${facultyId}/folders`, {
    method: 'POST',
    viewer,
    json: {
      categoryId,
      parentFolderId: parentFolderId ?? null,
      name,
    },
    fallback: 'Failed to create dossier folder',
  })
}

function buildFolderUploadBody({ categoryId, parentFolderId, files }) {
  const body = new FormData()

  body.append('categoryId', String(categoryId))

  if (parentFolderId) {
    body.append('parentFolderId', String(parentFolderId))
  }

  for (const file of files) {
    body.append('files', file)
    body.append('relativePath', file.webkitRelativePath || file.name)
    body.append('fileModifiedAt', fileTimestamp(file))
  }

  return body
}

export async function uploadDossierFolder(facultyId, { categoryId, parentFolderId, files }, viewer) {
  return request(`/api/dossiers/${facultyId}/folder-uploads`, {
    method: 'POST',
    viewer,
    body: buildFolderUploadBody({ categoryId, parentFolderId, files }),
    fallback: 'Failed to upload dossier folder',
  })
}
