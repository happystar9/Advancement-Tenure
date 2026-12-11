import { useState } from 'react'
import { SECONDARY_BUTTON } from '../button-styles.js'

function FetDeleteButton({ isSaving, onDelete }) {
  const [isConfirming, setIsConfirming] = useState(false)

  if (!isConfirming) {
    return (
      <div>
        <button
          type="button"
          onClick={() => setIsConfirming(true)}
          className="cursor-pointer text-sm font-semibold text-red-700 underline underline-offset-2 hover:text-red-800"
        >
          Delete team
        </button>
      </div>
    )
  }

  return (
    <div role="alert" className="flex flex-wrap items-center gap-3 rounded-xl bg-red-50 px-4 py-3 text-sm text-red-800 ring-1 ring-red-200">
      <span>Delete this team? The faculty member goes back to needing a FET team.</span>
      <button
        type="button"
        disabled={isSaving}
        onClick={onDelete}
        className="cursor-pointer rounded-xl bg-red-600 px-4 py-2 text-sm font-semibold text-white hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        Yes, delete
      </button>
      <button
        type="button"
        onClick={() => setIsConfirming(false)}
        className={SECONDARY_BUTTON}
      >
        Keep team
      </button>
    </div>
  )
}

export default FetDeleteButton
