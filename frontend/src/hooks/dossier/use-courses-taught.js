import { useQuery } from '@tanstack/react-query'
import { fetchCoursesTaught } from '../../api/courses-taught.js'

const COURSES_STALE_MS = 10 * 60 * 1000

function useCoursesTaught(facultyId) {
  const query = useQuery({
    queryKey: ['courses-taught', String(facultyId || '')],
    queryFn: () => fetchCoursesTaught(facultyId),
    enabled: Boolean(facultyId),
    staleTime: COURSES_STALE_MS,
  })

  return {
    courses: query.data ?? [],
    isLoading: query.isPending,
    hasError: query.isError,
    errorMessage: query.error?.message || '',
  }
}

export default useCoursesTaught
