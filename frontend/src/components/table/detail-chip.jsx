function DetailChip({ label, value, hideEmpty = false, isMuted = false }) {
  if (hideEmpty && (!value || value === '—')) {
    return null
  }

  return (
    <div className="flex flex-col">
      <span className="text-[10px] font-semibold tracking-wide text-gray-400 uppercase">{label}</span>
      <span className={`mt-0.5 text-xs ${isMuted ? 'text-gray-500' : 'font-medium text-badger-700'}`}>
        {value || '—'}
      </span>
    </div>
  )
}

export default DetailChip
