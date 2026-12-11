import { useCallback, useEffect, useState } from 'react'
import { ToastContext } from '../hooks/use-toast.js'

const TONE_CLASSES = {
  success: {
    box: 'border-green-200 bg-green-50 text-green-900',
    icon: 'text-green-700',
    button: 'text-green-700 hover:bg-green-100 focus-visible:ring-green-600',
  },
  error: {
    box: 'border-red-200 bg-red-50 text-red-900',
    icon: 'text-red-700',
    button: 'text-red-700 hover:bg-red-100 focus-visible:ring-red-600',
  },
}

function ToastIcon({ tone, className }) {
  if (tone === 'error') {
    return (
      <svg viewBox="0 0 24 24" className={className} fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7.5v5.5M12 16.5h.01" strokeLinecap="round" />
      </svg>
    )
  }

  return (
    <svg viewBox="0 0 24 24" className={className} fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
      <path d="m5 12 4 4L19 6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

function ToastProvider({ children }) {
  const [toast, setToast] = useState(null)
  const showToast = useCallback((message, tone = 'success') => setToast({ message, tone }), [])

  useEffect(() => {
    if (!toast) return undefined

    const timeout = setTimeout(() => setToast(null), 5000)
    return () => clearTimeout(timeout)
  }, [toast])

  const classes = TONE_CLASSES[toast?.tone] ?? TONE_CLASSES.success

  return (
    <ToastContext.Provider value={showToast}>
      {children}
      <div
        role="status"
        aria-live="polite"
        aria-atomic="true"
        className="pointer-events-none fixed right-4 bottom-4 left-4 z-[200] sm:left-auto sm:w-96"
      >
        {toast ? (
          <div className={`pointer-events-auto flex items-start gap-3 rounded-xl border p-4 shadow-lg ${classes.box}`}>
            <ToastIcon tone={toast.tone} className={`mt-0.5 h-5 w-5 shrink-0 ${classes.icon}`} />
            <p className="min-w-0 flex-1 break-words text-sm font-medium">{toast.message}</p>
            <button
              type="button"
              aria-label="Dismiss message"
              onClick={() => setToast(null)}
              className={`cursor-pointer rounded p-1 focus-visible:outline-none focus-visible:ring-2 ${classes.button}`}
            >
              <svg viewBox="0 0 16 16" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
                <path d="m4 4 8 8M12 4l-8 8" strokeLinecap="round" />
              </svg>
            </button>
          </div>
        ) : null}
      </div>
    </ToastContext.Provider>
  )
}

export default ToastProvider
