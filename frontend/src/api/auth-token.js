import openInNewTab from '../lib/open-in-new-tab.js'

const CSRF_HEADER = 'X-Requested-With'
const CSRF_HEADER_VALUE = 'facultyreviews'

export function apiFetch(path, options = {}) {
  const { headers, ...rest } = options

  return fetch(path, {
    ...rest,
    credentials: 'include',
    headers: { ...headers, [CSRF_HEADER]: CSRF_HEADER_VALUE },
  })
}

export async function openAuthenticatedFile(path) {
  const response = await apiFetch(path)

  if (!response.ok) {
    throw new Error('Failed to open file')
  }

  const blob = await response.blob()
  const objectUrl = URL.createObjectURL(blob)

  openInNewTab(objectUrl)
}

export async function downloadAuthenticatedFile(path, filename) {
  const response = await apiFetch(path)

  if (!response.ok) {
    throw new Error('Failed to download file')
  }

  const blob = await response.blob()
  const objectUrl = URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = objectUrl
  link.rel = 'noopener'

  if (filename) {
    link.download = filename
  }

  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(objectUrl)
}
