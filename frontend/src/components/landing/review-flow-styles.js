const STEP_TONE_CLASS = {
  action: 'border-badger-200 bg-badger-50 text-badger-800',
  waiting: 'border-yellow-200 bg-yellow-50 text-badger-800',
  done: 'border-green-200 bg-green-50 text-badger-800',
  idle: 'border-badger-100 bg-white text-gray-500',
}

// Tone classes set their own border color, so the selected border has to win over it.
const SELECTED_STEP_CLASS = 'border-orange-500! ring-2 ring-orange-500'
const INTERACTIVE_STEP_CLASS =
  'transition hover:border-badger-500 hover:shadow-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500 focus-visible:ring-offset-2'

export { STEP_TONE_CLASS, SELECTED_STEP_CLASS, INTERACTIVE_STEP_CLASS }
