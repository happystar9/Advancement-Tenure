import { useMutation, useQueryClient } from '@tanstack/react-query'
import {
  approveDossier,
  extendDossierDue,
  returnDossier,
  undoDossierApproval,
} from '../../api/dossier-approval.js'
import invalidateReviewTables from '../table/invalidate-review-tables.js'

function useDossierApproval(facultyId, viewer) {
  const client = useQueryClient()

  function refresh() {
    return invalidateReviewTables(client)
  }

  const approve = useMutation({
    mutationFn: () => approveDossier(facultyId, viewer),
    onSuccess: refresh,
  })
  const sendBack = useMutation({
    mutationFn: (payload) => returnDossier(facultyId, payload, viewer),
    onSuccess: refresh,
  })
  const undo = useMutation({
    mutationFn: () => undoDossierApproval(facultyId, viewer),
    onSuccess: refresh,
  })
  const extend = useMutation({
    mutationFn: (dueExtendedTo) => extendDossierDue(facultyId, dueExtendedTo, viewer),
    onSuccess: refresh,
  })
  const active = [approve, sendBack, undo, extend]

  return {
    approve,
    sendBack,
    undo,
    extend,
    isBusy: active.some((mutation) => mutation.isPending),
    error: active.find((mutation) => mutation.isError)?.error ?? null,
  }
}

export default useDossierApproval
