import { useQuery } from '@tanstack/react-query'
import { fetchAuditLogSummary } from '../../api/audit-logs.js'

function useAuditLogSummary() {
  return useQuery({
    queryKey: ['audit-log-summary'],
    queryFn: fetchAuditLogSummary,
  })
}

export default useAuditLogSummary
