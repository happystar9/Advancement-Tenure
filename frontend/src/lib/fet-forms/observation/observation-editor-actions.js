import { shouldDiscardObservationDraft } from '../shared/form-review-helpers.js'
import { isFormCMode, observationFormType } from '../forms/form-c-payload.js'

function createEmptySession() {
  return {
    active: null,
    createRequest: null,
    generation: 0,
    discardOnAbort: false,
    formType: null,
  }
}

function bumpSession(session) {
  session.generation += 1
  session.createRequest = null
}

function goBackToList(session, view, notice = '') {
  bumpSession(session)
  session.formType = null
  view.setEntryMode('choose')
  view.setActiveRecord(null)
  view.setActionError('')
  view.setListNotice(typeof notice === 'string' ? notice : '')
}

function openOnlineObservation(session, view, record) {
  const formType = observationFormType(record)

  session.discardOnAbort = false
  session.formType = formType
  bumpSession(session)
  view.setActionError('')
  view.setListNotice('')
  view.setActiveRecord(record)
  view.setFormKey(record?.id ? String(record.id) : 'new-observation')
  view.setEntryMode(formType)
}

function startObservation(session, view, mode) {
  session.discardOnAbort = true
  session.formType = isFormCMode(mode) ? mode : null
  view.setActionError('')
  view.setListNotice('')
  bumpSession(session)
  view.setActiveRecord(null)

  if (isFormCMode(mode)) {
    view.setFormKey(`new-observation-${mode}`)
  }

  view.setEntryMode(mode)
}

function closeObservationUpload(session, view, cancel) {
  if (session.discardOnAbort) {
    return cancel()
  }

  bumpSession(session)
  view.setEntryMode('choose')
  view.setActiveRecord(null)
  view.setActionError('')
}

async function submitObservation(session, view, writer, onSubmit, backToList, payload) {
  view.setIsWorking(true)
  view.setActionError('')

  try {
    const draft = await writer.ensureDraft(session.generation)

    await onSubmit(draft.id, payload)
    backToList('Observation submitted.')
  } finally {
    view.setIsWorking(false)
  }
}

async function submitObservationFile(session, view, writer, onSubmitFile, file, formType) {
  view.setIsWorking(true)
  view.setActionError('')
  session.formType = formType

  try {
    const draft = await writer.ensureDraft(session.generation)

    await onSubmitFile(draft.id, file, formType)
    session.discardOnAbort = false
    bumpSession(session)
    view.setActiveRecord(null)
    view.setListNotice('Observation submitted.')
  } catch (failure) {
    view.setActionError(failure.message || 'Could not submit the document.')
    throw failure
  } finally {
    view.setIsWorking(false)
  }
}

async function cancelDraft({ viewerFacultyId, session, writer, backToList }) {
  const isNewSession = session.discardOnAbort
  const pendingCreate = session.createRequest
  const current = session.active

  session.generation += 1

  if (!isNewSession) {
    backToList()
    return
  }

  if (pendingCreate) {
    try {
      await writer.discardIfNeeded(await pendingCreate)
    } catch {
      backToList()
      return
    }

    backToList()
    return
  }

  if (shouldDiscardObservationDraft(current, viewerFacultyId)) {
    await writer.discardIfNeeded(current)
  }

  backToList()
}

export {
  cancelDraft,
  closeObservationUpload,
  createEmptySession,
  goBackToList,
  openOnlineObservation,
  startObservation,
  submitObservation,
  submitObservationFile,
}
