import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { fetchEmailSettings, saveEmailSettings } from '../../api/email-settings.js'

const QUERY_KEY = ['email-settings']

function useEmailSettings() {
  const queryClient = useQueryClient()
  const settings = useQuery({ queryKey: QUERY_KEY, queryFn: fetchEmailSettings })
  const save = useMutation({
    mutationFn: saveEmailSettings,
    onSuccess: (next) => queryClient.setQueryData(QUERY_KEY, next),
  })

  return { settings, save }
}

export default useEmailSettings
