const PLACEHOLDER = '—'
const NOT_ON_FILE = 'Not on file'

function isBlank(value) {
  return !value || value === PLACEHOLDER
}

// Trimmed text, or the fallback when the value is empty or the dash placeholder.
function orFallback(value, fallback) {
  const text = String(value ?? '').trim()

  return isBlank(text) ? fallback : text
}

function orNotOnFile(value) {
  return orFallback(value, NOT_ON_FILE)
}

export { isBlank, orFallback, orNotOnFile }
