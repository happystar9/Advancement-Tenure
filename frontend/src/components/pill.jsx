const PILL_TONES = {
  neutral: 'bg-gray-100 text-gray-700',
  badger: 'bg-badger-100 text-badger-800',
  badgerSoft: 'bg-badger-50 text-badger-700',
  green: 'bg-green-100 text-green-800',
  greenSoft: 'bg-green-50 text-green-800',
  blue: 'bg-blue-100 text-blue-800',
  orange: 'bg-orange-50 text-orange-800',
  orangeStrong: 'bg-orange-100 text-orange-800',
  yellow: 'bg-yellow-50 text-amber-800',
  yellowStrong: 'bg-yellow-100 text-yellow-800',
  red: 'bg-red-100 text-red-800',
  redSoft: 'bg-red-50 text-red-700',
  pink: 'bg-pink-50 text-pink-700',
  rose: 'bg-rose-50 text-rose-700',
}

const PILL_RINGS = {
  neutral: 'ring-gray-200',
  badger: 'ring-badger-200',
  badgerSoft: 'ring-badger-200',
  green: 'ring-green-400',
  greenSoft: 'ring-green-200',
  blue: 'ring-blue-200',
  orange: 'ring-orange-200',
  orangeStrong: 'ring-orange-300',
  yellow: 'ring-yellow-200',
  yellowStrong: 'ring-yellow-300',
  red: 'ring-red-200',
  redSoft: 'ring-red-200',
  pink: 'ring-pink-200',
  rose: 'ring-rose-200',
}

const PILL_SIZES = {
  xs: 'px-2 py-0.5 text-[10px] font-medium',
  sm: 'px-2 py-0.5 text-[11px] font-medium',
  md: 'px-2.5 py-1 text-xs font-semibold',
}

function pillClassName({ tone, size, shape, hasRing, hasIcon, className }) {
  const toneKey = PILL_TONES[tone] ? tone : 'neutral'
  const ringClass = hasRing ? `ring-1 ${PILL_RINGS[toneKey]}` : ''
  const iconClass = hasIcon ? 'inline-flex items-center gap-1' : ''

  return [shape, PILL_SIZES[size] ?? PILL_SIZES.sm, PILL_TONES[toneKey], ringClass, iconClass, className]
    .filter(Boolean)
    .join(' ')
}

function Pill({ tone = 'neutral', size = 'sm', shape = 'rounded-full', hasRing = false, icon = null, className = '', children }) {
  const hasIcon = Boolean(icon)

  return (
    <span className={pillClassName({ tone, size, shape, hasRing, hasIcon, className })}>
      {icon}
      {children}
    </span>
  )
}

export default Pill
