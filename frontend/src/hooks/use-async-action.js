import { useRef, useState } from 'react'

const DEFAULT_ERROR = 'Something went wrong. Please try again.'

function useAsyncAction(action, fallbackMessage = DEFAULT_ERROR) {
  const [isPending, setIsPending] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const isRunningRef = useRef(false)

  async function run(...args) {
    if (isRunningRef.current) {
      return { isOk: false, result: undefined }
    }

    isRunningRef.current = true
    setIsPending(true)
    setErrorMessage('')

    try {
      const result = await action(...args)

      return { isOk: true, result }
    } catch (error) {
      setErrorMessage(error?.message || fallbackMessage)

      return { isOk: false, result: undefined }
    } finally {
      isRunningRef.current = false
      setIsPending(false)
    }
  }

  function clearError() {
    setErrorMessage('')
  }

  return { run, isPending, errorMessage, clearError }
}

export default useAsyncAction
