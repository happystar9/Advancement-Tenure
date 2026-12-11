import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useLocation } from 'react-router-dom'
import { fetchAdvancementPreference, saveAdvancementPreference } from '../../api/advancement-preference.js'
import useViewer from '../login/use-viewer.js'

function useAdvancementPreference(facultyId) {
  const viewer = useViewer()
  const { pathname } = useLocation()
  const queryClient = useQueryClient()
  const isLanding = pathname === '/facultylandingpage'
  const roleName = viewer.roleName || (isLanding ? 'faculty_member' : '')
  const viewerFacultyId = viewer.facultyId || (isLanding ? facultyId : null)
  const preferenceViewer = { ...viewer, roleName, facultyId: viewerFacultyId }
  const isOwnDossier = roleName === 'faculty_member'
    && Boolean(facultyId) && String(viewerFacultyId) === String(facultyId)
  const queryKey = ['advancement-preference', facultyId, viewerFacultyId, roleName]
  const preference = useQuery({
    queryKey,
    queryFn: () => fetchAdvancementPreference(facultyId, preferenceViewer),
    enabled: isOwnDossier,
    refetchOnWindowFocus: true,
  })
  const save = useMutation({
    mutationFn: (wantsAdvancement) => saveAdvancementPreference(facultyId, wantsAdvancement, preferenceViewer),
    onSuccess: async (nextPreference) => {
      queryClient.setQueryData(queryKey, nextPreference)
      await queryClient.invalidateQueries({ queryKey: ['table-data'] })
    },
    onError: () => queryClient.invalidateQueries({ queryKey }),
  })

  return { isOwnDossier, preference, save }
}

export default useAdvancementPreference
