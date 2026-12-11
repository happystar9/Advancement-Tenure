import { useQuery } from '@tanstack/react-query'
import { fetchMyFetTeams } from '../../../api/fet-teams.js'
import { teamsForFaculty } from '../../../lib/fet-forms/shared/form-review-helpers.js'

function useAssignedReviews(facultyId) {
  const query = useQuery({
    queryKey: ['fet-teams', 'mine', facultyId ?? ''],
    queryFn: () => fetchMyFetTeams(facultyId),
    enabled: Boolean(facultyId),
  })

  const allTeams = query.data?.teams ?? []

  return {
    teams: teamsForFaculty(allTeams, facultyId),
    allTeams,
    viewer: query.data?.viewer ?? null,
    isLoading: Boolean(facultyId) && query.isPending,
    hasError: query.isError,
  }
}

export default useAssignedReviews
