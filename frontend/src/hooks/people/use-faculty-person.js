import { useQuery } from '@tanstack/react-query'
import { fetchFacultyPerson } from '../../api/auth.js'

function useFacultyPerson(facultyId) {
  return useQuery({
    queryKey: ['faculty-person', String(facultyId || '')],
    queryFn: () => fetchFacultyPerson(facultyId),
    enabled: Boolean(facultyId),
  })
}

export default useFacultyPerson
