import useAssignedReviews from './use-assigned-reviews.js'
import useSyncedTeamRole from '../shared/use-synced-team-role.js'
import useViewer from '../../login/use-viewer.js'

function requestedTeam(teams, requestedReviewId) {
  if (!requestedReviewId) {
    return teams[0]
  }

  return teams.find((item) => String(item.reviewId) === requestedReviewId)
}

function useAssignedTeam() {
  const routeViewer = useViewer()
  const assigned = useAssignedReviews(routeViewer.facultyId)
  const team = requestedTeam(assigned.teams, routeViewer.reviewId)
  const teamRole = useSyncedTeamRole(routeViewer.roleName, team, routeViewer.facultyId)

  const viewer = {
    ...routeViewer,
    roleName: teamRole,
  }

  const reviewId = team ? String(team.reviewId) : ''

  return { routeViewer, assigned, team, viewer, reviewId }
}

export default useAssignedTeam
