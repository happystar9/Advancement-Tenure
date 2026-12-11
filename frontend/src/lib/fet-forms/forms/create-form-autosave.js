function createFormAutosave(save, delayMs = 800) {
  let skipFirst = true
  let timer = null
  let pendingForm = null
  let inFlight = Promise.resolve()
  let isDisposed = false
  let shouldIgnoreSaves = false

  function startSave(form) {
    inFlight = Promise.resolve(save(form))
    return inFlight
  }

  function schedule(form) {
    if (isDisposed || shouldIgnoreSaves) {
      return
    }

    if (skipFirst) {
      skipFirst = false
      return
    }

    pendingForm = form
    clearTimeout(timer)
    timer = setTimeout(function runSave() {
      timer = null
      const toSave = pendingForm
      pendingForm = null
      startSave(toSave)
    }, delayMs)
  }

  async function flush() {
    if (isDisposed || shouldIgnoreSaves) {
      return
    }

    if (timer) {
      clearTimeout(timer)
      timer = null
    }

    if (pendingForm != null) {
      const toSave = pendingForm
      pendingForm = null
      await startSave(toSave)
      return
    }

    await inFlight
  }

  async function cancelPending() {
    if (isDisposed) {
      return
    }

    shouldIgnoreSaves = true

    if (timer) {
      clearTimeout(timer)
      timer = null
    }

    pendingForm = null
    await inFlight
  }

  function dispose() {
    isDisposed = true
    clearTimeout(timer)
    timer = null
    pendingForm = null
  }

  return { schedule, flush, cancelPending, dispose }
}

export default createFormAutosave
