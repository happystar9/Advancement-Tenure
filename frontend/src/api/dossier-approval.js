import { request } from './request.js'

function approveDossier(facultyId, viewer) {
  return request(`/api/dossiers/${facultyId}/approve`, {
    method: 'POST',
    viewer,
    fallback: 'Could not approve this dossier.',
  })
}

function returnDossier(facultyId, { note, dueExtendedTo }, viewer) {
  return request(`/api/dossiers/${facultyId}/return`, {
    method: 'POST',
    viewer,
    json: { note, dueExtendedTo: dueExtendedTo || null },
    fallback: 'Could not return this dossier.',
  })
}

function undoDossierApproval(facultyId, viewer) {
  return request(`/api/dossiers/${facultyId}/undo-approval`, {
    method: 'POST',
    viewer,
    fallback: 'Could not pull this dossier back from the FET.',
  })
}

function extendDossierDue(facultyId, dueExtendedTo, viewer) {
  return request(`/api/dossiers/${facultyId}/due-extension`, {
    method: 'PATCH',
    viewer,
    json: { dueExtendedTo: dueExtendedTo || null },
    fallback: 'Could not change the dossier due date.',
  })
}

export { approveDossier, extendDossierDue, returnDossier, undoDossierApproval }
