import { useState } from 'react'

function useFormTransition() {
  const [isTransitioning, setIsTransitioning] = useState(false)
  const [transitionError, setTransitionError] = useState('')

  async function transition(flush, action) {
    setIsTransitioning(true)
    setTransitionError('')

    try {
      await flush?.()
      await action()
    } catch (failure) {
      setTransitionError(failure.message || 'Could not change views. Please try again.')
    } finally {
      setIsTransitioning(false)
    }
  }

  return { isTransitioning, transitionError, transition }
}

export default useFormTransition
