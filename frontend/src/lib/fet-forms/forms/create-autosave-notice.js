function createAutosaveNotice(onSaved, delayMs = 1500) {
  let latestForm
  let timer = null
  let isDisposed = false

  function cancel() {
    clearTimeout(timer)
    timer = null
  }

  function changed(form) {
    latestForm = form
    cancel()
  }

  function saved(form) {
    if (isDisposed || form !== latestForm) return

    cancel()
    timer = setTimeout(() => {
      timer = null
      if (!isDisposed && form === latestForm) onSaved()
    }, delayMs)
  }

  function dispose() {
    isDisposed = true
    cancel()
  }

  return { changed, saved, cancel, dispose }
}

export default createAutosaveNotice
