import { PRIMARY_BUTTON, REMOVE_LINK, SECONDARY_BUTTON } from '../button-styles.js'

const FIELD_FOCUS = 'outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-200'

function dropZoneClass({ isDragging = false, isDisabled = false } = {}) {
  if (isDisabled) {
    return 'border-badger-200 bg-badger-50/40 opacity-50'
  }

  if (isDragging) {
    return 'border-orange-400 bg-orange-50'
  }

  return 'border-badger-200 bg-badger-50/40 hover:border-badger-400 hover:bg-badger-50'
}

export { PRIMARY_BUTTON, SECONDARY_BUTTON, REMOVE_LINK, FIELD_FOCUS, dropZoneClass }
