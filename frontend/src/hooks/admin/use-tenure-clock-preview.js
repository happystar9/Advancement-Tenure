import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { previewFacultyRecordClock } from '../../api/faculty-record.js'

const CLOCK_KEYS = ['hired', 'track', 'tenureReduction', 'tenureEligible']

function clockFields(draft) {
  return Object.fromEntries(CLOCK_KEYS.map((key) => [key, draft?.[key] ?? '']))
}

// The linked eligibility, reduction and review semesters for an unsaved draft, from the backend.
function useTenureClockPreview(facultyId, draft, changedKey, viewer) {
  const fields = clockFields(draft)
  const isEnabled = Boolean(facultyId && draft)
  const query = useQuery({
    queryKey: ['faculty-record-clock', String(facultyId || ''), changedKey || '', ...CLOCK_KEYS.map((key) => fields[key])],
    queryFn: () => previewFacultyRecordClock(facultyId, fields, changedKey || '', viewer),
    enabled: isEnabled,
    placeholderData: keepPreviousData,
  })

  return isEnabled ? query.data ?? null : null
}

export default useTenureClockPreview
