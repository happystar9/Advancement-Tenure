import { todayIso, toIsoDate } from '../../format-date.js'

const REASON_OPTIONS = [
  { value: 'masquerading', label: 'Masquerading' },
  { value: 'removal', label: 'Removals' },
  { value: 'after_hours', label: 'After hours' },
  { value: 'unknown_actor', label: 'Unknown person' },
]

function presetRange(days) {
  const start = new Date()

  start.setDate(start.getDate() - days)

  return { from: toIsoDate(start), to: todayIso() }
}

function reasonLabel(value) {
  return REASON_OPTIONS.find((option) => option.value === value)?.label ?? value
}

export { REASON_OPTIONS, presetRange, reasonLabel }
