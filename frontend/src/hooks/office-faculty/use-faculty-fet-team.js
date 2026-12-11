import { useQuery } from '@tanstack/react-query'
import { fetchFetTeams } from '../../api/fet-teams.js'

function startedTime(team) {
  const time = Date.parse(team.dateStarted || team.createdAt || '')

  return Number.isNaN(time) ? 0 : time
}

// A faculty member's open FET review comes first; with none open, their most recent one.
function teamForFaculty(teams, facultyId) {
  const own = (teams ?? []).filter((team) => String(team.facultyId) === String(facultyId))
  const newestFirst = [...own].sort((a, b) => startedTime(b) - startedTime(a))

  return newestFirst.find((team) => !team.isFetForward) ?? newestFirst[0] ?? null
}

function useViewerFetTeams(viewer) {
  const viewerId = viewer?.facultyId ?? null
  const roleName = viewer?.roleName ?? null

  return useQuery({
    queryKey: ['fet-teams', viewerId ?? '', roleName ?? ''],
    queryFn: () => fetchFetTeams(viewerId, roleName, viewer?.staffId ?? null),
    enabled: Boolean(viewerId || roleName),
  })
}

function useFacultyFetTeam(facultyId, viewer) {
  const query = useViewerFetTeams(viewer)

  return {
    team: teamForFaculty(query.data?.teams, facultyId),
    isLoading: query.isPending,
    hasError: query.isError,
  }
}

// Which faculty have a FET review on file, so the list only offers review progress to them.
function useHasFetReview(viewer) {
  const query = useViewerFetTeams(viewer)
  const facultyIds = new Set((query.data?.teams ?? []).map((team) => String(team.facultyId)))

  return function hasFetReview(facultyId) {
    return facultyIds.has(String(facultyId))
  }
}

export { useHasFetReview }
export default useFacultyFetTeam
