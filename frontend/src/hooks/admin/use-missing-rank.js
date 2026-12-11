import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { fetchMissingRank, saveMissingRank } from '../../api/banner-conflicts.js'

function useMissingRank() {
  const client = useQueryClient()
  const people = useQuery({
    queryKey: ['banner-conflicts', 'missing-rank'],
    queryFn: fetchMissingRank,
  })
  const save = useMutation({
    mutationFn: ({ facultyId, rank, rankStartedOn }) => saveMissingRank(facultyId, rank, rankStartedOn),
    onSuccess: () => client.invalidateQueries(),
  })

  return { people, save }
}

export default useMissingRank
