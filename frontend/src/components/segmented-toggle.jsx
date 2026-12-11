const SIZE_CLASSES = {
  sm: 'px-3 py-1 text-xs',
  md: 'px-4 py-1.5 text-sm',
}

function SegmentedToggle({ options, value, onChange, size = 'md', ariaLabel }) {
  const sizeClass = SIZE_CLASSES[size] ?? SIZE_CLASSES.md

  return (
    <div role="group" aria-label={ariaLabel} className="inline-flex rounded-lg border border-badger-200 bg-white p-0.5">
      {options.map((option) => {
        const isActive = option.id === value

        return (
          <button
            key={option.id}
            type="button"
            aria-pressed={isActive}
            onClick={() => onChange(option.id)}
            className={`cursor-pointer rounded-md font-semibold transition-colors ${sizeClass} ${
              isActive ? 'bg-badger-700 text-white' : 'text-badger-700 hover:bg-badger-50'
            }`}
          >
            {option.label}
          </button>
        )
      })}
    </div>
  )
}

export default SegmentedToggle
