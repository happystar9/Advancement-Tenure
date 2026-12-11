import { useCallback, useState } from 'react'
import { signedInStaffId } from '../../lib/masquerade/masquerade-session.js'

const MAX_RECENT = 2
const KEY_PREFIX = 'snow-masquerade-recent'

function storageKey() {
  return `${KEY_PREFIX}-${signedInStaffId() ?? 'admin'}`
}

function readRecent() {
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey()))

    return Array.isArray(saved) ? saved.filter((item) => item?.key && item?.label).slice(0, MAX_RECENT) : []
  } catch {
    return []
  }
}

function writeRecent(items) {
  try {
    localStorage.setItem(storageKey(), JSON.stringify(items))
  } catch {
    // Storage can be full or blocked; the list is only a shortcut.
  }
}

function withRecent(items, entry) {
  const saved = {
    key: entry.key,
    label: entry.label,
    roleName: entry.roleName ?? null,
    roleNames: entry.roleNames ?? [],
    facultyId: entry.facultyId ?? null,
    staffId: entry.staffId ?? null,
  }

  return [saved, ...items.filter((item) => item.key !== entry.key)].slice(0, MAX_RECENT)
}

// The people this admin masqueraded as most recently, newest first, kept in this browser.
function useRecentMasquerades() {
  const [recent, setRecent] = useState(readRecent)

  const remember = useCallback((entry) => {
    const next = withRecent(readRecent(), entry)

    writeRecent(next)
    setRecent(next)
  }, [])

  return { recent, remember }
}

export { withRecent }
export default useRecentMasquerades
