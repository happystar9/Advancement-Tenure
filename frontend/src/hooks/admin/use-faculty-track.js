import { useMutation, useQueryClient } from '@tanstack/react-query'
import { saveFacultyTrack } from '../../api/banner-conflicts.js'

function useFacultyTrack() {
  const client = useQueryClient()

  return useMutation({
    mutationFn: ({ facultyId, tenureStatus }) => saveFacultyTrack(facultyId, tenureStatus),
    onSuccess: () => client.invalidateQueries(),
  })
}

export default useFacultyTrack
