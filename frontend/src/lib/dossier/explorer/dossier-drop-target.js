// One drag can happen at a time, so a single shared key decides which folder shows the drop highlight.

// Browsers repeat dragover while a drag sits over the page, so a key that goes this long without one is left over from a cancelled drag.
const STALE_DRAG_MS = 1000

const listeners = new Set()

let activeDropKey = null

let staleTimer = null

function getActiveDropKey() {
  return activeDropKey
}

function notifyListeners() {
  listeners.forEach((listener) => listener())
}

function setActiveDropKey(key) {
  clearTimeout(staleTimer)
  staleTimer = key ? setTimeout(clearActiveDropKey, STALE_DRAG_MS) : null

  if (key === activeDropKey) return

  activeDropKey = key
  notifyListeners()
}

function clearActiveDropKey() {
  setActiveDropKey(null)
}

// The innermost folder under the pointer marks the event so its ancestors and the window leave the highlight alone.
function claimDropEvent(nativeEvent) {
  if (nativeEvent.isDossierDropClaimed) return false

  nativeEvent.isDossierDropClaimed = true

  return true
}

function isLeavingWindow({ relatedTarget, clientX, clientY }, width, height) {
  if (relatedTarget) return false

  return clientX <= 0 || clientY <= 0 || clientX >= width || clientY >= height
}

function handleWindowDragOver(event) {
  if (!event.isDossierDropClaimed) clearActiveDropKey()
}

function handleWindowDragLeave(event) {
  if (isLeavingWindow(event, window.innerWidth, window.innerHeight)) clearActiveDropKey()
}

const WINDOW_LISTENERS = {
  dragover: handleWindowDragOver,
  dragleave: handleWindowDragLeave,
  drop: clearActiveDropKey,
  dragend: clearActiveDropKey,
}

function toggleWindowListeners(shouldListen) {
  if (typeof window === 'undefined') return

  Object.entries(WINDOW_LISTENERS).forEach(([type, handler]) => {
    if (shouldListen) {
      window.addEventListener(type, handler)
    } else {
      window.removeEventListener(type, handler)
    }
  })
}

function subscribeDropTarget(listener) {
  listeners.add(listener)
  if (listeners.size === 1) toggleWindowListeners(true)

  return function unsubscribe() {
    listeners.delete(listener)
    if (listeners.size === 0) toggleWindowListeners(false)
  }
}

export {
  STALE_DRAG_MS,
  claimDropEvent,
  clearActiveDropKey,
  getActiveDropKey,
  isLeavingWindow,
  setActiveDropKey,
  subscribeDropTarget,
}
