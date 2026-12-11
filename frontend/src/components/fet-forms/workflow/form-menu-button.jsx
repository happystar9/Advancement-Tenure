import { useRef, useState } from 'react'
import useCloseOnOutside from '../../../hooks/use-close-on-outside.js'

function FormMenuButton({ label, forms, onOpen, className = '' }) {
  const [isOpen, setIsOpen] = useState(false)
  const menuRef = useRef(null)

  useCloseOnOutside(menuRef, isOpen, () => setIsOpen(false))

  function openForm(formId) {
    setIsOpen(false)
    onOpen(formId)
  }

  return (
    <div ref={menuRef} className="relative">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        aria-expanded={isOpen}
        aria-haspopup="menu"
        className={className}
      >
        {label}
      </button>
      {isOpen ? (
        <ul
          role="menu"
          className="absolute right-0 left-0 z-20 mt-2 overflow-hidden rounded-xl border border-badger-200 bg-white shadow-lg"
        >
          {forms.map((form) => (
            <li key={form.id} role="none" className="border-t border-badger-100 first:border-t-0">
              <button
                type="button"
                role="menuitem"
                onClick={() => openForm(form.id)}
                className="flex w-full cursor-pointer items-center justify-between gap-3 px-4 py-2.5 text-left text-sm text-badger-800 hover:bg-badger-50"
              >
                <span>{form.name}</span>
                <span className="shrink-0 text-xs font-semibold text-badger-700">Open</span>
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  )
}

export default FormMenuButton
