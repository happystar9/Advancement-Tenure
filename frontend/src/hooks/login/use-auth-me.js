import { useQuery } from '@tanstack/react-query'
import { fetchMe } from '../../api/auth.js'

function useAuthMe() {
  return useQuery({
    queryKey: ['auth-me'],
    queryFn: fetchMe,
    retry: false,
  })
}

export default useAuthMe
