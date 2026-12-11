import { request } from './request.js'

function fetchFacultyRecord(facultyId, viewer) {
  return request(`/api/faculty/${facultyId}/record`, {
    viewer,
    fallback: 'Could not load the tenure record.',
  })
}

function saveFacultyRecord(facultyId, fields, viewer) {
  return request(`/api/faculty/${facultyId}/record`, {
    method: 'PATCH',
    viewer,
    json: { fields },
    fallback: 'Could not save the tenure record.',
  })
}

function revertFacultyRecordField(facultyId, field, viewer) {
  return request(`/api/faculty/${facultyId}/record/revert`, {
    method: 'POST',
    viewer,
    json: { field },
    fallback: 'Could not revert the field to the Banner value.',
  })
}

function previewFacultyRecordClock(facultyId, fields, changed, viewer) {
  return request(`/api/faculty/${facultyId}/record/preview`, {
    method: 'POST',
    viewer,
    json: { fields, changed },
    fallback: 'Could not work out the tenure clock.',
  })
}

export { fetchFacultyRecord, previewFacultyRecordClock, revertFacultyRecordField, saveFacultyRecord }
