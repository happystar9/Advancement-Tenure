import { useRef, useState } from 'react'
import createObservationWriter from '../../../lib/fet-forms/observation/create-observation-writer.js'
import { isFormCMode } from '../../../lib/fet-forms/forms/form-c-payload.js'
import {
  cancelDraft,
  closeObservationUpload,
  createEmptySession,
  goBackToList,
  openOnlineObservation,
  startObservation,
  submitObservation,
  submitObservationFile,
} from '../../../lib/fet-forms/observation/observation-editor-actions.js'

function useObservationEditor({
  viewerFacultyId,
  canWrite,
  onCreateDraft,
  onSave,
  onSubmit,
  onSubmitFile,
  onDiscard,
  onAddEvidence,
  onRemoveEvidence,
  initialMode = 'choose',
}) {
  const [entryMode, setEntryMode] = useState(initialMode)
  const [active, setActive] = useState(null)
  const [formKey, setFormKey] = useState('new-observation')
  const [isWorking, setIsWorking] = useState(false)
  const [actionError, setActionError] = useState('')
  const [listNotice, setListNotice] = useState('')
  const sessionRef = useRef({
    ...createEmptySession(),
    formType: isFormCMode(initialMode) ? initialMode : null,
    discardOnAbort: isFormCMode(initialMode),
  })

  const isOwner =
    !active || String(active.observerFacultyId) === String(viewerFacultyId)
  const isReadOnly =
    Boolean(active?.status === 'submitted') || !canWrite || !isOwner

  function setActiveRecord(record) {
    sessionRef.current.active = record
    setActive(record)
  }

  const view = {
    setEntryMode,
    setFormKey,
    setIsWorking,
    setActionError,
    setListNotice,
    setActiveRecord,
  }

  function getWriter() {
    return createObservationWriter({
      getSession() {
        return sessionRef.current
      },
      setActive: setActiveRecord,
      onCreateDraft,
      onSave,
      onDiscard,
    })
  }

  function backToList(notice = '') {
    return goBackToList(sessionRef.current, view, notice)
  }

  function cancel() {
    return cancelDraft({
      viewerFacultyId,
      session: sessionRef.current,
      writer: getWriter(),
      backToList,
    })
  }

  return {
    entryMode,
    active,
    formKey,
    isWorking,
    actionError,
    listNotice,
    isReadOnly,
    start(mode) {
      startObservation(sessionRef.current, view, mode)
    },
    backToList,
    cancel,
    hasSavedDraft() {
      return Boolean(sessionRef.current.active?.id || sessionRef.current.createRequest)
    },
    closeUpload() {
      return closeObservationUpload(sessionRef.current, view, cancel)
    },
    autosave(payload) {
      return getWriter().autosave(payload)
    },
    submit(payload) {
      return submitObservation(
        sessionRef.current,
        view,
        getWriter(),
        onSubmit,
        backToList,
        payload,
      )
    },
    submitFile(file, formType) {
      return submitObservationFile(
        sessionRef.current,
        view,
        getWriter(),
        onSubmitFile,
        file,
        formType,
      )
    },
    async addEvidence(criterionIndex, file) {
      const draft = await getWriter().ensureDraft(sessionRef.current.generation)

      setActiveRecord(await onAddEvidence(draft.id, criterionIndex, file))
    },
    async removeEvidence(evidenceId) {
      setActiveRecord(await onRemoveEvidence(sessionRef.current.active.id, evidenceId))
    },
    viewObservation(record) {
      openOnlineObservation(sessionRef.current, view, record)
    },
  }
}

export default useObservationEditor
