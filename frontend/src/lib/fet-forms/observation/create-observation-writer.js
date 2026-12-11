function createObservationWriter({
  getSession,
  setActive,
  onCreateDraft,
  onSave,
  onDiscard,
}) {
  async function discardIfNeeded(record) {
    if (!record?.id || !onDiscard) {
      return
    }

    try {
      await onDiscard(record.id)
    } catch {
      return
    }
  }

  async function ensureDraft(writeGeneration) {
    const session = getSession()
    const current = session.active

    if (current?.id) {
      return current
    }

    if (!session.createRequest) {
      session.createRequest = onCreateDraft(session.formType).catch(function onCreateFailed(error) {
        session.createRequest = null
        throw error
      })
    }

    const created = await session.createRequest

    if (session.generation === writeGeneration) {
      setActive(created)
    }

    return created
  }

  async function autosave(payload) {
    const session = getSession()
    const writeGeneration = session.generation
    const draft = await ensureDraft(writeGeneration)

    if (session.generation !== writeGeneration && session.discardOnAbort) {
      await discardIfNeeded(draft)
      return
    }

    const row = await onSave(draft.id, payload)

    if (session.generation !== writeGeneration) {
      if (session.discardOnAbort) {
        await discardIfNeeded(row)
      }

      return
    }

    setActive(row)
  }

  return { autosave, discardIfNeeded, ensureDraft }
}

export default createObservationWriter
