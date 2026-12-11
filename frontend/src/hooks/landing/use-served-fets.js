import useAssignedReviews from '../fet-forms/page/use-assigned-reviews.js'
import { useFetWorkflows } from '../fet-forms/page/use-fet-workflow.js'
import useSwitchRole from '../login/use-switch-role.js'
import useToast from '../use-toast.js'
import { nextServedDue, nextServedItem, servedFetItems, servedTeams } from '../../lib/landing/served-fets.js'

function useServedFets(facultyId) {
  const switchRole = useSwitchRole()
  const showToast = useToast()
  const assigned = useAssignedReviews(facultyId)
  const teams = servedTeams(assigned.teams, facultyId)
  const workflows = useFetWorkflows(teams.map((team) => String(team.reviewId)), facultyId)
  const workflowFor = (team) => workflows[teams.indexOf(team)]
  const items = servedFetItems(
    teams,
    facultyId,
    (team) => workflowFor(team)?.stepDue,
    (team) => workflowFor(team)?.isStepOverdue,
  )

  async function open(item) {
    try {
      await switchRole(item.roleName, '/home', { reviewId: item.reviewId })
    } catch (error) {
      showToast(error?.message || 'Could not open this FET', 'error')
    }
  }

  return {
    items,
    nextDue: nextServedDue(items),
    isNextDueOverdue: Boolean(nextServedItem(items)?.isDueOverdue),
    isLoading: assigned.isLoading,
    open,
  }
}

export default useServedFets
