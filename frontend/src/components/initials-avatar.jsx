import initialsFor from '../lib/initials.js'

const SIZE_CLASSES = {
  sm: 'h-7 w-7 text-[10px]',
  md: 'h-9 w-9 text-xs',
}

const DEFAULT_TONE = 'bg-badger-100 text-badger-700'

// Shows the person's initials in a circle; text replaces them, e.g. "+2" for a hidden count.
function InitialsAvatar({ name = '', text, size = 'md', tone = DEFAULT_TONE, title, isDecorative = false, className = '' }) {
  const sizeClass = SIZE_CLASSES[size] ?? SIZE_CLASSES.md

  return (
    <span
      title={title}
      aria-hidden={isDecorative || undefined}
      className={`flex items-center justify-center rounded-full font-semibold ${sizeClass} ${tone} ${className}`.trim()}
    >
      {text ?? initialsFor(name)}
    </span>
  )
}

export default InitialsAvatar
