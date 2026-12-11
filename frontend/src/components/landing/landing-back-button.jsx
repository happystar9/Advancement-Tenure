import { useNavigate } from 'react-router-dom'
import { SECONDARY_BUTTON } from '../button-styles.js'

function LandingBackButton({ onClick, to, label = 'Back to path', showArrow = true, disabled = false }) {
  const navigate = useNavigate()

  function go() {
    if (onClick) {
      onClick()
      return
    }

    if (to) {
      navigate(to)
    }
  }

  return (
    <button
      type="button"
      disabled={disabled}
      onClick={go}
      className={`${SECONDARY_BUTTON} inline-flex w-fit items-center gap-2`}
    >
      {showArrow ? (
        <svg
          viewBox="0 0 24 24"
          className="h-4 w-4 shrink-0"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <path d="M19 12H5" />
          <path d="M11 6l-6 6 6 6" />
        </svg>
      ) : null}
      {label}
    </button>
  )
}

export default LandingBackButton
