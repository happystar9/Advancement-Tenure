// Links in emails open /open?as=<role>&review=<id>&to=<path>. These helpers read and check
// those links, and remember one across sign-in so the person still lands where it pointed.

const OPEN_PATH = '/open'
const PENDING_KEY = 'snow-pending-link'
const FALLBACK_PATH = '/home'

// Only paths inside this app, never another site or the /open page itself.
function safePath(value) {
  const path = String(value || '')

  if (!path.startsWith('/') || path.startsWith('//') || path.includes('\\')) {
    return FALLBACK_PATH
  }

  if (path === OPEN_PATH || path.startsWith(`${OPEN_PATH}?`) || path.startsWith(`${OPEN_PATH}/`)) {
    return FALLBACK_PATH
  }

  return path
}

function positiveId(value) {
  const id = Number(value)

  return Number.isInteger(id) && id > 0 ? id : null
}

function readEmailLink(searchParams) {
  const params = new URLSearchParams(searchParams)

  return {
    roleName: params.get('as') || null,
    reviewId: positiveId(params.get('review')),
    path: safePath(params.get('to')),
  }
}

function isEmailLink(pathname) {
  return pathname === OPEN_PATH
}

function savePendingLink(pathAndQuery) {
  try {
    sessionStorage.setItem(PENDING_KEY, pathAndQuery)
  } catch {
    // Without storage the person lands on their default page after signing in.
  }
}

function takePendingLink() {
  try {
    const value = sessionStorage.getItem(PENDING_KEY)
    sessionStorage.removeItem(PENDING_KEY)

    return value && value.startsWith(`${OPEN_PATH}?`) ? value : null
  } catch {
    return null
  }
}

export { FALLBACK_PATH, OPEN_PATH, isEmailLink, readEmailLink, safePath, savePendingLink, takePendingLink }
