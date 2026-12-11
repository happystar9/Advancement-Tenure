import StatusPage from '../status-page.jsx'
import { isFetRole } from '../../../lib/login/role-path.js'

function AssignedTeamGate({
  setup,
  isLoading = false,
  hasError = false,
  shouldRequireFetRole = false,
  signInMessage = 'Sign in as an evaluation team member to load assigned reviews.',
  loadingMessage = 'Loading assigned reviews...',
  errorMessage = 'Could not load assigned reviews.',
  noTeamView = <StatusPage message="You are not assigned to this Faculty Evaluation Team." />,
  children,
}) {
  const { routeViewer, assigned, team } = setup
  const hasFetRole = !shouldRequireFetRole || isFetRole(routeViewer.roleName)

  if (!routeViewer.facultyId || !hasFetRole) {
    return <StatusPage message={signInMessage} />
  }

  if (assigned.isLoading || isLoading) {
    return <StatusPage message={loadingMessage} />
  }

  if (assigned.hasError || hasError) {
    return <StatusPage message={errorMessage} />
  }

  if (!team) {
    return noTeamView
  }

  return typeof children === 'function' ? children() : children
}

export default AssignedTeamGate
