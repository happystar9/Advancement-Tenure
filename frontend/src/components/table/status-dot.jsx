const DOT_COLOR = {
  'Not started': 'bg-orange-500',
  'Building dossier': 'bg-gray-400',
  'In FET': 'bg-blue-600',
  'In A&T': 'bg-purple-500',
  'With Provost': 'bg-indigo-500',
  'With President': 'bg-indigo-500',
  'With Board': 'bg-indigo-500',
  Complete: 'bg-green-600',
  Active: 'bg-green-600',
}

function StatusDot({ value }) {
  if (!value || value === '—') {
    return '—'
  }

  return (
    <span className="inline-flex items-center gap-2 text-gray-800">
      <span className={`size-1.5 shrink-0 rounded-full ${DOT_COLOR[value] ?? 'bg-gray-400'}`} aria-hidden="true" />
      {value}
    </span>
  )
}

export default StatusDot
