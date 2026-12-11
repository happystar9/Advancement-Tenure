import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../button-styles.js'

// The "Fill out online" and "Upload PDF" pair that starts a form; children add more buttons after them.
function FormStartActions({
  showFill = true,
  showUpload = true,
  fillLabel = 'Fill out online',
  isWorking = false,
  onFill,
  onUpload,
  className = 'flex flex-wrap items-center gap-2',
  children = null,
}) {
  return (
    <div className={className}>
      {showFill ? (
        <button type="button" onClick={onFill} disabled={isWorking} className={PRIMARY_BUTTON}>
          {fillLabel}
        </button>
      ) : null}
      {showUpload ? (
        <button type="button" onClick={onUpload} disabled={isWorking} className={SECONDARY_BUTTON}>
          Upload PDF
        </button>
      ) : null}
      {children}
    </div>
  )
}

export default FormStartActions
