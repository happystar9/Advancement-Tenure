import { useEffect, useRef } from 'react'

function isInside(refs, target) {
  return refs.some((ref) => ref.current?.contains(target))
}

function useCloseOnOutside(refs, isOpen, onClose, { shouldCloseOnScroll = false } = {}) {
  const refList = Array.isArray(refs) ? refs : [refs]
  const refListRef = useRef(refList)
  const onCloseRef = useRef(onClose)

  useEffect(() => {
    refListRef.current = refList
    onCloseRef.current = onClose
  })

  useEffect(() => {
    if (!isOpen) {
      return undefined
    }

    function closeOnOutsideClick(event) {
      if (!isInside(refListRef.current, event.target)) {
        onCloseRef.current(event)
      }
    }

    function closeOnEscape(event) {
      if (event.key === 'Escape') {
        onCloseRef.current(event)
      }
    }

    function closeOnMove(event) {
      onCloseRef.current(event)
    }

    document.addEventListener('mousedown', closeOnOutsideClick)
    document.addEventListener('keydown', closeOnEscape)

    if (shouldCloseOnScroll) {
      window.addEventListener('scroll', closeOnMove, true)
      window.addEventListener('resize', closeOnMove)
    }

    return () => {
      document.removeEventListener('mousedown', closeOnOutsideClick)
      document.removeEventListener('keydown', closeOnEscape)
      window.removeEventListener('scroll', closeOnMove, true)
      window.removeEventListener('resize', closeOnMove)
    }
  }, [isOpen, shouldCloseOnScroll])
}

export default useCloseOnOutside
