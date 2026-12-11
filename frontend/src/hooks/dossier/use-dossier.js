import { useQuery, useQueryClient } from '@tanstack/react-query'
import {
  addDossierDoc,
  createDossierFolder,
  deleteDossierDoc,
  deleteDossierFolder,
  chooseDossierCycle,
  fetchDossier,
  submitDossier,
  uploadDossierFolder,
} from '../../api/dossiers.js'
import useViewer from '../login/use-viewer.js'
import useToast from '../use-toast.js'
import saveMixedUpload from './save-mixed-upload.js'
import { savedMessage } from '../../lib/admin/aa-upload/upload-payload-files.js'

async function saveDossierAdd(facultyId, payload, viewer) {
  if (payload.kind === 'empty-folder') {
    await createDossierFolder(facultyId, payload, viewer)
    return
  }

  if (payload.kind === 'disk-folder') {
    await uploadDossierFolder(facultyId, payload, viewer)
    return
  }

  await addDossierDoc(facultyId, payload, viewer)
}

function useDossier(facultyId) {
  const viewer = useViewer()
  const showToast = useToast()
  const queryClient = useQueryClient()
  const queryKey = ['dossier', String(facultyId || '')]
  const query = useQuery({
    queryKey,
    queryFn: () => fetchDossier(facultyId),
    enabled: Boolean(facultyId),
  })
  const dossier = query.data ?? null
  const isLoading = query.isLoading
  const canAdd = Boolean(dossier?.canAdd) && !isLoading

  async function refreshDossier() {
    const nextDossier = await fetchDossier(facultyId)
    queryClient.setQueryData(queryKey, nextDossier)
  }

  function showSavedToast(count) {
    showToast(savedMessage(count))
  }

  async function addMixed(payload) {
    const { savedCount, failures } = await saveMixedUpload(facultyId, payload, viewer)

    if (savedCount > 0) {
      await refreshDossier()
      showSavedToast(savedCount)
    }

    if (failures.length > 0) {
      throw new Error(`Could not upload ${failures.join('; ')}.`)
    }
  }

  async function addDoc(payload) {
    if (payload.kind === 'mixed') {
      await addMixed(payload)
      return
    }

    await saveDossierAdd(facultyId, payload, viewer)
    await refreshDossier()
    if (payload.kind === 'empty-folder') {
      showToast(`Folder "${payload.name}" created.`)
    } else {
      showSavedToast(payload.files?.length ?? 1)
    }
  }

  async function removeDoc(docId) {
    await deleteDossierDoc(facultyId, docId, viewer)
    await refreshDossier()
    showToast('File deleted successfully.')
  }

  async function removeFolder(folderId) {
    await deleteDossierFolder(facultyId, folderId, viewer)
    await refreshDossier()
    showToast('Folder deleted successfully.')
  }

  async function submit() {
    await submitDossier(facultyId, viewer)
    await refreshDossier()
  }

  function replaceDossier(nextDossier) {
    queryClient.setQueryData(queryKey, nextDossier)
  }

  async function chooseCycle(choice) {
    const nextDossier = await chooseDossierCycle(facultyId, choice, viewer)
    replaceDossier(nextDossier)
  }

  return {
    categories: dossier?.categories ?? [],
    facultyName: dossier?.facultyName ?? null,
    walk: dossier?.walk ?? null,
    observations: dossier?.observations ?? [],
    submittedAt: dossier?.submittedAt ?? null,
    needsAaReview: Boolean(dossier?.needsAaReview),
    aaStatus: dossier?.aaStatus ?? null,
    aaReturnNote: dossier?.aaReturnNote ?? '',
    aaReturnNotes: dossier?.aaReturnNotes ?? [],
    aaDecidedAt: dossier?.aaDecidedAt ?? null,
    dueExtendedTo: dossier?.dueExtendedTo ?? null,
    needsCycleChoice: Boolean(dossier?.needsCycleChoice),
    hasPastDossier: Boolean(dossier?.hasPastDossier),
    hasFet: Boolean(dossier?.hasFet),
    isFetReviewDue: Boolean(dossier?.isFetReviewDue),
    fetAssignedOn: dossier?.fetAssignedOn ?? null,
    fetTeam: dossier?.fetTeam ?? [],
    letterStatus: dossier?.letterStatus ?? null,
    reviews: dossier?.reviews ?? [],
    deadlines: dossier?.deadlines ?? {},
    progress: dossier?.progress ?? null,
    reviewSteps: dossier?.reviewSteps ?? [],
    isLoading: Boolean(facultyId) && isLoading,
    hasError: Boolean(facultyId) && query.isError && query.data === undefined,
    canAdd,
    addDoc,
    removeDoc,
    removeFolder,
    refresh: refreshDossier,
    submit,
    replaceDossier,
    chooseCycle,
  }
}

export default useDossier
