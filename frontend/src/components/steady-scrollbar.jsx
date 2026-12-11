import useScrollThumb from '../hooks/use-scroll-thumb.js'

// Full size whenever it shows, unlike overlay scroll bars that start thin. It appears while the pointer is over
// the list (or the thumb is being dragged). Put it next to the scrolling element inside a relative wrapper with
// the group/scroll class, and hide that element's own bar with the hidden-scrollbar class.
function SteadyScrollbar({ scrollRef }) {
  const { thumb, isDragging, thumbHandlers, pageTowards } = useScrollThumb(scrollRef)

  if (!thumb.isScrollable) {
    return null
  }

  return (
    <div
      aria-hidden="true"
      onPointerDown={pageTowards}
      className={`absolute top-0 right-1 bottom-0 w-2.5 cursor-pointer transition-opacity duration-200 ${
        isDragging ? 'opacity-100' : 'opacity-0 group-hover/scroll:opacity-100'
      }`}
    >
      <div
        {...thumbHandlers}
        style={{ height: thumb.height, transform: `translateY(${thumb.top}px)` }}
        className="mx-auto w-1.5 cursor-pointer touch-none rounded-full bg-badger-400/70"
      />
    </div>
  )
}

export default SteadyScrollbar
