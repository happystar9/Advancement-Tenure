import { useQuery } from '@tanstack/react-query'
import { fetchAcademicTerms } from '../../api/academic-terms.js'
import { springSemesterEnd } from '../../lib/fet-create/fet-due-date.js'

// The default FET packet due date: the end of the coming spring semester.
function useSpringDueDate() {
  const termsQuery = useQuery({
    queryKey: ['academic-terms'],
    queryFn: fetchAcademicTerms,
    staleTime: 5 * 60_000,
  })

  if (termsQuery.isLoading) {
    return ''
  }

  return springSemesterEnd(termsQuery.data ?? [])
}

export default useSpringDueDate
