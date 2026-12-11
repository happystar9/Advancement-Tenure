import { useEffect } from 'react'

// Without onClose the dialog cannot be dismissed; the caller closes it by choosing an action.
function FileDialog({
  title,
  description,
  onClose,
  children,
  panelClassName = 'max-w-lg',
  shouldCloseOnOutsideClick = true,
}) {
  useEffect(() => {
    if (!onClose) {
      return undefined
    }

    function onKeyDown(event) {
      if (event.key === 'Escape') {
        onClose()
      }
    }

    document.addEventListener('keydown', onKeyDown)

    return () => {
      document.removeEventListener('keydown', onKeyDown)
    }
  }, [onClose])

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
      onClick={shouldCloseOnOutsideClick ? onClose : undefined}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="file-dialog-title"
        className={`w-full rounded-2xl bg-white p-5 shadow-2xl ring-1 ring-badger-100 ${panelClassName}`}
        onClick={(event) => event.stopPropagation()}
      >
        <h3 id="file-dialog-title" className="text-base font-semibold text-badger-800">
          {title}
        </h3>
        {description ? <p className="mt-1 text-xs text-gray-500">{description}</p> : null}
        {children}
      </div>
    </div>
  )
}

export default FileDialog
