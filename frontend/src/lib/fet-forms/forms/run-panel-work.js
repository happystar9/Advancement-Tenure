async function runPanelWork({ setIsWorking, setActionError, work, back, notice, errorFallback }) {
  setIsWorking(true)
  setActionError('')

  try {
    await work()

    if (notice) {
      back(notice)
    }
  } catch (failure) {
    setActionError(failure.message || errorFallback)
    throw failure
  } finally {
    setIsWorking(false)
  }
}

export default runPanelWork
