import { useEffect } from 'react'

const MASQUERADE_EVENT = 'snow:masquerade'

// Asks the app shell to start masquerading as this person, from anywhere on the page.
function requestMasquerade(node) {
  document.dispatchEvent(new CustomEvent(MASQUERADE_EVENT, { detail: node }))
}

function useMasqueradeEvent(startMasquerade) {
  useEffect(() => {
    function handleMasquerade(event) {
      startMasquerade(event.detail)
    }

    document.addEventListener(MASQUERADE_EVENT, handleMasquerade)

    return () => {
      document.removeEventListener(MASQUERADE_EVENT, handleMasquerade)
    }
  }, [startMasquerade])
}

export { requestMasquerade }
export default useMasqueradeEvent
