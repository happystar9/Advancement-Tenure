const MIN_THUMB_PX = 24

// Where the thumb sits and how tall it is, from the scrolling element's sizes.
function thumbGeometry({ scrollTop, scrollHeight, clientHeight }) {
  const maxScroll = scrollHeight - clientHeight

  if (clientHeight <= 0 || maxScroll <= 1) {
    return { top: 0, height: 0, isScrollable: false }
  }

  const height = Math.max(MIN_THUMB_PX, (clientHeight / scrollHeight) * clientHeight)
  const top = (Math.min(Math.max(scrollTop, 0), maxScroll) / maxScroll) * (clientHeight - height)

  return { top, height, isScrollable: true }
}

// How far the list scrolls for each pixel the thumb is dragged.
function scrollPerThumbPixel({ scrollHeight, clientHeight }, thumbHeight) {
  const thumbTravel = clientHeight - thumbHeight

  return thumbTravel > 0 ? (scrollHeight - clientHeight) / thumbTravel : 0
}

export { MIN_THUMB_PX, scrollPerThumbPixel, thumbGeometry }
