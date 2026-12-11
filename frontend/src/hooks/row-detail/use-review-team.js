import { useQuery } from '@tanstack/react-query'
import { fetchFetTeams } from '../../api/fet-teams.js'
import { teamForReview } from '../../lib/table/row-detail.js'

// Admins and deans look at teams they are not on, so ask for every team the role can see.
function useReviewTeam(reviewId, viewer) {
  const facultyId = viewer?.facultyId ?? null
  const roleName = viewer?.roleName ?? null
  const query = useQuery({
    queryKey: ['fet-teams', facultyId ?? '', roleName ?? ''],
    queryFn: () => fetchFetTeams(facultyId, roleName, viewer?.staffId ?? null),
    enabled: Boolean(facultyId || roleName),
  })

  return teamForReview(query.data?.teams, reviewId)
}

export default useReviewTeam
