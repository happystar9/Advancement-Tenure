import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { fetchFacultyRecord, revertFacultyRecordField, saveFacultyRecord } from '../../api/faculty-record.js'

function recordKey(facultyId) {
  return ['faculty-record', String(facultyId || '')]
}

function useFacultyRecord(facultyId, viewer) {
  const client = useQueryClient()
  const record = useQuery({
    queryKey: recordKey(facultyId),
    queryFn: () => fetchFacultyRecord(facultyId, viewer),
    enabled: Boolean(facultyId),
  })
  const save = useMutation({
    mutationFn: (fields) => saveFacultyRecord(facultyId, fields, viewer),
    onSuccess: (updated) => client.setQueryData(recordKey(facultyId), updated),
  })
  const revert = useMutation({
    mutationFn: (field) => revertFacultyRecordField(facultyId, field, viewer),
    onSuccess: (updated) => client.setQueryData(recordKey(facultyId), updated),
  })

  return { record, save, revert }
}

export default useFacultyRecord
