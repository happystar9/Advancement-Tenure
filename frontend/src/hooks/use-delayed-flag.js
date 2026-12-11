import { useEffect, useState } from 'react'

const SHOW_DELAY_MS = 200

// Turns on only after the flag has stayed on for the delay, so quick saves never flash a loading indicator.
function useDelayedFlag(isOn, delayMs = SHOW_DELAY_MS) {
  const [isShown, setIsShown] = useState(false)

  useEffect(() => {
    if (!isOn) {
      return undefined
    }

    const timer = setTimeout(() => setIsShown(true), delayMs)

    return () => {
      clearTimeout(timer)
      setIsShown(false)
    }
  }, [isOn, delayMs])

  return isOn && isShown
}

export default useDelayedFlag
