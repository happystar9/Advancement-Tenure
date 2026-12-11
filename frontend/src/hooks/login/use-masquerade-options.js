import { useQuery } from '@tanstack/react-query'
import { fetchAdminPeople } from '../../api/auth.js'
import { fetchAllFetTeams } from '../../api/fet-teams.js'

// Both lists are the signed-in admin's, so they stay the same while masquerading as someone else.
function useMasqueradeOptions(isEnabled) {
  const peopleQuery = useQuery({
    queryKey: ['admin-people'],
    queryFn: fetchAdminPeople,
    enabled: isEnabled,
  })

  const teamsQuery = useQuery({
    queryKey: ['fet-teams', 'all'],
    queryFn: fetchAllFetTeams,
    enabled: isEnabled,
  })

  return {
    people: peopleQuery.isError ? [] : peopleQuery.data ?? [],
    teams: teamsQuery.isError ? [] : teamsQuery.data?.teams ?? [],
    isLoading: peopleQuery.isLoading,
  }
}

export default useMasqueradeOptions
