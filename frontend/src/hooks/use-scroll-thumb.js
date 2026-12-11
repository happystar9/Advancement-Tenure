import { useEffect, useRef, useState } from 'react'
import { scrollPerThumbPixel, thumbGeometry } from '../lib/scroll-thumb.js'

function useThumbMeasure(scrollRef) {
  const [thumb, setThumb] = useState({ top: 0, height: 0, isScrollable: false })

  useEffect(() => {
    const element = scrollRef.current

    if (!element) {
      return undefined
    }

    function measure() {
      setThumb(thumbGeometry(element))
    }

    measure()
    element.addEventListener('scroll', measure, { passive: true })

    // Opening or closing a section changes the content height without resizing the list itself.
    const resizeObserver = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(measure)
    const mutationObserver = typeof MutationObserver === 'undefined' ? null : new MutationObserver(measure)

    resizeObserver?.observe(element)
    mutationObserver?.observe(element, { childList: true, subtree: true })

    return () => {
      element.removeEventListener('scroll', measure)
      resizeObserver?.disconnect()
      mutationObserver?.disconnect()
    }
  }, [scrollRef])

  return thumb
}

// A scroll thumb drawn by the page, for lists whose browser scroll bar would shrink to a thin overlay.
function useScrollThumb(scrollRef) {
  const thumb = useThumbMeasure(scrollRef)
  const drag = useRef(null)
  const [isDragging, setIsDragging] = useState(false)

  function startDrag(event) {
    const element = scrollRef.current

    event.preventDefault()
    event.stopPropagation()
    event.currentTarget.setPointerCapture?.(event.pointerId)
    drag.current = {
      startY: event.clientY,
      startScroll: element.scrollTop,
      ratio: scrollPerThumbPixel(element, thumb.height),
    }
    setIsDragging(true)
  }

  function moveDrag(event) {
    if (drag.current) {
      scrollRef.current.scrollTop = drag.current.startScroll + (event.clientY - drag.current.startY) * drag.current.ratio
    }
  }

  function endDrag() {
    drag.current = null
    setIsDragging(false)
  }

  // Clicking the bar above or below the thumb moves one page that way, like a browser scroll bar.
  function pageTowards(event) {
    const element = scrollRef.current
    const barTop = event.currentTarget.getBoundingClientRect().top
    const direction = event.clientY - barTop < thumb.top ? -1 : 1

    event.preventDefault()
    element.scrollBy({ top: direction * element.clientHeight * 0.9 })
  }

  return {
    thumb,
    isDragging,
    thumbHandlers: { onPointerDown: startDrag, onPointerMove: moveDrag, onPointerUp: endDrag, onPointerCancel: endDrag },
    pageTowards,
  }
}

export default useScrollThumb
