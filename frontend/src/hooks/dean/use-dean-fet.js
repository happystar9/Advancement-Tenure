import { useQuery, useQueryClient } from '@tanstack/react-query'
import { createFetTeam, deleteFetTeam, fetchFacultyPool, fetchFetTeams, updateFetTeam } from '../../api/fet-teams.js'
import useTableQuery from '../table/use-table-query.js'
import useAsyncAction from '../use-async-action.js'
import { TABLES } from '../../lib/table/role-tables.js'
import invalidateReviewTables from '../table/invalidate-review-tables.js'
import { asNewReviewCandidate } from '../../lib/fet-create/fet-candidate-review.js'

const EMPTY_FILTERS = {
  search: '',
  scope: 'all',
  year: '',
  sort: '',
  dir: 'asc',
  department: '',
  rank: '',
  track: '',
}

function useDeanFet(viewer) {
  const facultyId = viewer?.facultyId ?? null
  const roleName = viewer?.roleName ?? null
  const staffId = viewer?.staffId ?? null

  const queryClient = useQueryClient()
  const saveAction = useAsyncAction(persistTeam, 'Could not save the evaluation team')
  const deleteAction = useAsyncAction(removeTeam, 'Could not delete the evaluation team')

  const rosterQuery = useTableQuery(
    TABLES['division-faculty'],
    'dean-fet-candidates',
    { ...EMPTY_FILTERS, allYears: true },
    facultyId,
    roleName,
  )

  const teamsQuery = useQuery({
    queryKey: ['fet-teams', facultyId ?? '', roleName ?? ''],
    queryFn: () => fetchFetTeams(facultyId, roleName, staffId),
    enabled: Boolean(facultyId || roleName),
  })

  const poolQuery = useQuery({
    queryKey: ['faculty-pool'],
    queryFn: fetchFacultyPool,
  })

  const teams = teamsQuery.data?.teams ?? []
  const rosterDivision = rosterQuery.data?.rows?.[0]?.division ?? ''
  const deanDivision = roleName === 'admin'
    ? ''
    : (teamsQuery.data?.viewer?.division ?? rosterDivision)
  // Only an open review blocks a new team; ended or finished reviews do not.
  const assignedFacultyIds = new Set(teams.filter((team) => team.isOpen).map((team) => String(team.facultyId)))
  const facultyOptions = (rosterQuery.data?.rows ?? [])
    .filter((person) => !assignedFacultyIds.has(String(person.id)))
    .map(asNewReviewCandidate)

  function refreshTeams() {
    return invalidateReviewTables(queryClient, [['faculty-pool']])
  }

  async function persistTeam(payload) {
    const isExistingTeam = teams.some((team) => team.reviewId === payload.reviewId)

    if (isExistingTeam) {
      await updateFetTeam(facultyId, roleName, payload.reviewId, payload, staffId)
    } else {
      await createFetTeam(facultyId, roleName, payload, staffId)
    }

    await refreshTeams()
  }

  async function removeTeam(reviewId) {
    await deleteFetTeam(facultyId, roleName, reviewId, staffId)
    await refreshTeams()
  }

  async function saveTeam(payload) {
    deleteAction.clearError()
    const outcome = await saveAction.run(payload)

    return outcome.isOk
  }

  async function deleteTeam(reviewId) {
    saveAction.clearError()
    const outcome = await deleteAction.run(reviewId)

    return outcome.isOk
  }

  function clearSaveError() {
    saveAction.clearError()
    deleteAction.clearError()
  }

  return {
    teams,
    isTeamsLoading: teamsQuery.isPending,
    facultyOptions,
    pool: poolQuery.data ?? [],
    deanDivision,
    isSaving: saveAction.isPending || deleteAction.isPending,
    saveError: saveAction.errorMessage || deleteAction.errorMessage,
    saveTeam,
    deleteTeam,
    clearSaveError,
  }
}

export default useDeanFet
