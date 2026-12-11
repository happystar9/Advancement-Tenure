import { useState } from 'react'
import useAsyncAction from './use-async-action.js'

function useConfirmAction(action, fallbackMessage) {
  const [isOpen, setIsOpen] = useState(false)
  const { run, isPending, errorMessage, clearError } = useAsyncAction(action, fallbackMessage)

  function open() {
    clearError()
    setIsOpen(true)
  }

  function close() {
    if (isPending) {
      return
    }

    clearError()
    setIsOpen(false)
  }

  async function confirm(...args) {
    const outcome = await run(...args)

    if (outcome.isOk) {
      setIsOpen(false)
    }

    return outcome
  }

  return { isOpen, isPending, errorMessage, open, close, confirm }
}

export default useConfirmAction
