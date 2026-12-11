import { useState } from 'react'

const ONE_LINE = 90

function previewParts(text) {
  const sentence = text.match(/^(.+?[.!?])(?:\s+|$)([\s\S]*)$/)
  const first = sentence ? sentence[1] : text
  const after = sentence ? sentence[2] : ''

  if (first.length <= ONE_LINE) {
    return { preview: first, rest: after }
  }

  const cutAt = first.lastIndexOf(' ', ONE_LINE)
  const index = cutAt > 40 ? cutAt : ONE_LINE
  const preview = first.slice(0, index).trim()
  const rest = `${first.slice(index).trim()} ${after}`.trim()

  return { preview, rest }
}

function SeeMoreText({ text, className = '' }) {
  const [isOpen, setIsOpen] = useState(false)
  const { preview, rest } = previewParts(text || '')

  if (!text) {
    return null
  }

  function blockSummary(event) {
    event.preventDefault()
    event.stopPropagation()
  }

  function toggle(event) {
    blockSummary(event)
    setIsOpen((open) => !open)
  }

  if (isOpen) {
    return (
      <p className={`text-sm text-gray-500 ${className}`}>
        {text}{' '}
        <button
          type="button"
          aria-expanded="true"
          onMouseDown={blockSummary}
          onClick={toggle}
          className="cursor-pointer font-medium text-badger-700 underline"
        >
          See less
        </button>
      </p>
    )
  }

  return (
    <p className={`flex min-w-0 items-baseline gap-1 text-sm text-gray-500 ${className}`}>
      <span className="min-w-0 truncate">{preview}</span>
      {rest ? (
        <button
          type="button"
          aria-expanded="false"
          onMouseDown={blockSummary}
          onClick={toggle}
          className="shrink-0 cursor-pointer font-medium text-badger-700 underline"
        >
          See more
        </button>
      ) : null}
    </p>
  )
}

export default SeeMoreText
