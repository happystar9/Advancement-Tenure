import { useState } from 'react'
import { formatDateTime } from '../../../lib/format-date.js'
import { previousResponseLabel, previousResponsesHint } from '../../../lib/fet-forms/letter/letter-response.js'
import LetterResponseAttachments from './letter-response-attachments.jsx'

function PreviousResponse({ item, onViewFile }) {
  const [isCopied, setIsCopied] = useState(false)

  async function copyText() {
    try {
      await navigator.clipboard.writeText(item.content)
      setIsCopied(true)
    } catch {
      setIsCopied(false)
    }
  }

  return (
    <li className="rounded-xl border border-gray-200 bg-gray-50 px-4 py-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-xs text-gray-500">
          {previousResponseLabel(item, formatDateTime(item.updatedAt))}
        </p>
        {item.content ? (
          <button
            type="button"
            onClick={copyText}
            className="cursor-pointer rounded-lg border border-badger-200 bg-white px-2.5 py-1 text-xs font-semibold text-badger-700 hover:bg-badger-50"
          >
            {isCopied ? 'Copied' : 'Copy text'}
          </button>
        ) : null}
      </div>
      {item.content ? (
        <p className="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-gray-800">{item.content}</p>
      ) : (
        <p className="mt-2 text-sm text-gray-500">No written response.</p>
      )}
      <LetterResponseAttachments files={item.attachments} onViewFile={onViewFile} />
    </li>
  )
}

function PreviousResponses({ items = [], onViewFile }) {
  const [isOpen, setIsOpen] = useState(false)

  if (items.length === 0) {
    return null
  }

  const label = items.length === 1 ? 'Your previous response' : `Your previous responses (${items.length})`

  return (
    <section className="rounded-xl border border-badger-100 bg-white px-4 py-3">
      <button
        type="button"
        onClick={() => setIsOpen((open) => !open)}
        aria-expanded={isOpen}
        className="flex w-full cursor-pointer items-center justify-between gap-3 text-left text-sm font-semibold text-badger-800"
      >
        <span>
          {label}
          <span className="ml-2 font-normal text-gray-500">{previousResponsesHint(items)}</span>
        </span>
        <span className="text-xs text-badger-700">{isOpen ? 'Hide' : 'Show'}</span>
      </button>
      {isOpen ? (
        <ul className="mt-3 grid gap-3">
          {items.map((item) => (
            <PreviousResponse key={item.id} item={item} onViewFile={onViewFile} />
          ))}
        </ul>
      ) : null}
    </section>
  )
}

export default PreviousResponses
