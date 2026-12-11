const CELL_CLASS = 'border-b border-badger-200 p-3 text-xs font-semibold text-badger-700 sm:border-r'

function invalidBorder(isInvalid) {
  return isInvalid ? 'border-red-600 focus:border-red-600' : 'border-badger-200 focus:border-orange-500'
}

function RequiredMark({ isRequired }) {
  return isRequired ? <span className="text-red-700"> *</span> : null
}

function StaticField({ label, value }) {
  return (
    <div className={CELL_CLASS}>
      <span>{label}</span>
      <p className="mt-2 block w-full cursor-default rounded-lg border border-gray-200 bg-gray-100 px-3 py-2 text-sm font-normal text-gray-600">
        {value}
      </p>
    </div>
  )
}

function Field({
  label,
  placeholder = '',
  value = '',
  type = 'text',
  isReadOnly = false,
  isRequired = false,
  isInvalid = false,
  inputId,
  listId,
  className = '',
  onChange,
}) {
  return (
    <label className={`${CELL_CLASS} ${className}`.trim()}>
      <span>
        {label}
        <RequiredMark isRequired={isRequired} />
      </span>
      <input
        id={inputId}
        type={type}
        list={listId}
        value={value}
        placeholder={placeholder}
        readOnly={isReadOnly}
        aria-required={isRequired || undefined}
        aria-invalid={isInvalid || undefined}
        onChange={(event) => onChange?.(event.target.value)}
        className={`mt-2 block w-full rounded-lg border bg-white px-3 py-2 text-sm font-normal text-badger-800 outline-none ${invalidBorder(isInvalid)}`}
      />
      {isInvalid ? <span className="mt-1 block font-normal text-red-700">Required</span> : null}
    </label>
  )
}

function PromptTextarea({
  value = '',
  isReadOnly = false,
  isRequired = false,
  isInvalid = false,
  inputId,
  className = '',
  onChange,
}) {
  return (
    <textarea
      id={inputId}
      rows="3"
      value={value}
      readOnly={isReadOnly}
      aria-required={isRequired || undefined}
      aria-invalid={isInvalid || undefined}
      onChange={(event) => onChange?.(event.target.value)}
      className={`block resize-y rounded-lg border bg-white px-3 py-2 text-sm text-badger-800 outline-none ${invalidBorder(isInvalid)} ${className}`}
    />
  )
}

export { Field, PromptTextarea, RequiredMark, StaticField }
