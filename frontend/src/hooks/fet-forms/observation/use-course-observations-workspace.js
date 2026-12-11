import { useCallback, useRef } from 'react'
import useObservationEditor from './use-observation-editor.js'
import useFormTransition from '../forms/use-form-transition.js'
import useToast from '../../use-toast.js'
import { isFormCMode, observationFormType } from '../../../lib/fet-forms/forms/form-c-payload.js'
import { initialObservationMode, ownObservationDrafts } from '../../../lib/fet-forms/observation/observation-page-state.js'

function scrollToTop() {
  window.scrollTo({ top: 0, left: 0, behavior: 'instant' })
}

function observationGroups(observations, viewerFacultyId) {
  function isOwn(item) {
    return String(item.observerFacultyId) === String(viewerFacultyId)
  }

  const drafts = observations.filter((item) => isOwn(item) && item.status !== 'submitted')
  const ownSubmitted = observations.filter((item) => isOwn(item) && item.status === 'submitted')

  return {
    yours: [...drafts, ...ownSubmitted],
    team: observations.filter((item) => !isOwn(item) && item.status === 'submitted'),
  }
}

function useCourseObservationsWorkspace({
  onBackToReviewSteps,
  viewerFacultyId,
  canWrite,
  observations,
  onCreateDraft,
  onSave,
  onSubmit,
  onSubmitFile,
  onDiscard,
  onAddEvidence,
  onRemoveEvidence,
}) {
  const editorOptions = {
    viewerFacultyId, canWrite, onCreateDraft, onSave, onSubmit, onSubmitFile, onDiscard,
    onAddEvidence, onRemoveEvidence,
  }
  const editor = useObservationEditor({
    ...editorOptions,
    initialMode: initialObservationMode(observations, viewerFacultyId, canWrite),
  })
  const uploadEditor = useObservationEditor(editorOptions)
  const showToast = useToast()
  const flushRef = useRef(null)
  const registerFlush = useCallback((flush) => {
    flushRef.current = flush
  }, [])
  const { isTransitioning, transitionError, transition } = useFormTransition()
  const isOnline = isFormCMode(editor.entryMode)
  const isWorking = editor.isWorking || uploadEditor.isWorking || isTransitioning
  const { yours, team } = observationGroups(observations, viewerFacultyId)
  const drafts = ownObservationDrafts(observations, viewerFacultyId)
  const hasListedObservations = yours.length > 0 || team.length > 0

  async function submitOnline(payload) {
    await editor.submit(payload)
    showToast?.('Observation submitted.')
    scrollToTop()
  }

  async function submitUpload(file, formType) {
    await uploadEditor.submitFile(file, formType)
    editor.backToList()
    showToast?.('Observation submitted.')
    scrollToTop()
  }

  function closeUpload() {
    if (!uploadEditor.isWorking) uploadEditor.closeUpload()
  }

  function selectModality(mode) {
    const draft = drafts.find(
      (item) => item.source === 'form' && observationFormType(item) === mode,
    )
    if (draft) {
      editor.viewObservation(draft)
    } else {
      editor.start(mode)
    }
  }

  function startUpload(flush) {
    return transition(flush, () => uploadEditor.start('upload'))
  }

  function returnToObservations() {
    if (isWorking) {
      return
    }

    return transition(flushRef.current, () => {
      if (!editor.hasSavedDraft() && !hasListedObservations) {
        onBackToReviewSteps()
        return
      }

      editor.backToList()
      scrollToTop()
    })
  }

  return {
    editor,
    isUploadOpen: uploadEditor.entryMode === 'upload',
    isOnline,
    isWorking,
    transitionError,
    yours,
    team,
    hasSubmittedObservation: yours.some((item) => item.status === 'submitted'),
    isBackToReviewSteps: !isOnline || (!editor.active && !hasListedObservations),
    isFirstOwnObservation: !yours.some((item) => String(item.id) !== String(editor.active?.id)),
    registerFlush,
    submitOnline,
    submitUpload,
    closeUpload,
    cancel: () => transition(undefined, editor.cancel),
    changeModality: (mode) => transition(undefined, () => selectModality(mode)),
    startUpload,
    startUploadFromForm: () => startUpload(flushRef.current),
    returnToObservations,
  }
}

export default useCourseObservationsWorkspace
