import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { fetchMyEmailPreference, saveMyEmailPreference } from '../../api/email-settings.js'

const QUERY_KEY = ['my-email-preference']

function useMyEmailPreference() {
  const queryClient = useQueryClient()
  const preference = useQuery({ queryKey: QUERY_KEY, queryFn: fetchMyEmailPreference })
  const save = useMutation({
    mutationFn: saveMyEmailPreference,
    onSuccess: (next) => queryClient.setQueryData(QUERY_KEY, next),
  })

  return { preference, save }
}

export default useMyEmailPreference
