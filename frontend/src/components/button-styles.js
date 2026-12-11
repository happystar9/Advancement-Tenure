const DISABLED = 'disabled:cursor-not-allowed disabled:opacity-60'

const PRIMARY_BUTTON =
  `cursor-pointer rounded-xl bg-badger-700 px-4 py-2 text-sm font-semibold text-white hover:bg-badger-800 ${DISABLED}`

const SECONDARY_BUTTON =
  `cursor-pointer rounded-xl border border-badger-200 bg-white px-4 py-2 text-sm font-semibold text-badger-700 hover:bg-badger-50 ${DISABLED}`

const DANGER_BUTTON =
  `cursor-pointer rounded-xl bg-red-700 px-4 py-2 text-sm font-semibold text-white hover:bg-red-800 ${DISABLED}`

const DANGER_OUTLINE_BUTTON =
  `cursor-pointer rounded-xl border border-red-300 bg-white px-4 py-2 text-sm font-semibold text-red-800 hover:bg-red-50 ${DISABLED}`

const SUCCESS_BUTTON =
  `cursor-pointer rounded-xl bg-green-700 px-4 py-2 text-sm font-semibold text-white hover:bg-green-800 ${DISABLED}`

const ACCENT_BUTTON =
  `cursor-pointer rounded-xl bg-orange-500 px-5 py-2 text-sm font-semibold text-white hover:bg-orange-600 ${DISABLED}`

const COMPACT_SECONDARY_BUTTON =
  `cursor-pointer rounded-xl border border-badger-200 bg-white px-3 py-1.5 text-sm font-semibold text-badger-700 hover:bg-badger-50 ${DISABLED}`

const SMALL_PRIMARY_BUTTON =
  `cursor-pointer whitespace-nowrap rounded-xl bg-badger-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-badger-800 ${DISABLED}`

const SMALL_SECONDARY_BUTTON =
  `cursor-pointer whitespace-nowrap rounded-xl border border-badger-200 bg-white px-3 py-1.5 text-xs font-semibold text-badger-700 hover:bg-badger-50 ${DISABLED}`

const SMALL_DANGER_BUTTON =
  `cursor-pointer whitespace-nowrap rounded-xl bg-red-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-red-800 ${DISABLED}`

const XS_SECONDARY_BUTTON =
  `cursor-pointer whitespace-nowrap rounded-xl border border-badger-200 bg-white px-2.5 py-1 text-xs font-semibold text-badger-700 hover:bg-badger-50 ${DISABLED}`

const TEXT_BUTTON =
  'cursor-pointer text-sm font-semibold text-badger-600 hover:text-badger-800 disabled:cursor-not-allowed disabled:opacity-50'

const LINK_BUTTON =
  'cursor-pointer text-left text-sm font-medium text-badger-700 underline hover:text-orange-700'

const CLEAR_LINK =
  'cursor-pointer rounded-xl px-2.5 py-1.5 text-xs font-semibold text-badger-600 underline-offset-2 hover:text-orange-700 hover:underline'

const REMOVE_LINK =
  'shrink-0 cursor-pointer text-xs font-medium text-gray-500 hover:text-badger-700 disabled:cursor-not-allowed disabled:opacity-50'

export {
  ACCENT_BUTTON,
  CLEAR_LINK,
  COMPACT_SECONDARY_BUTTON,
  DANGER_BUTTON,
  DANGER_OUTLINE_BUTTON,
  LINK_BUTTON,
  PRIMARY_BUTTON,
  REMOVE_LINK,
  SECONDARY_BUTTON,
  SMALL_DANGER_BUTTON,
  SMALL_PRIMARY_BUTTON,
  SMALL_SECONDARY_BUTTON,
  SUCCESS_BUTTON,
  TEXT_BUTTON,
  XS_SECONDARY_BUTTON,
}
