const DISMISSED = 'dismissed'

function wasDismissed(key) {
  try {
    return window.sessionStorage.getItem(key) === DISMISSED
  } catch {
    return false
  }
}

function rememberDismissed(key) {
  try {
    window.sessionStorage.setItem(key, DISMISSED)
  } catch {
    // Storage can be blocked; the notice then only closes for this page view.
  }
}

export { rememberDismissed, wasDismissed }
