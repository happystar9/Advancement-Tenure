import { formatDate } from '../../../lib/admin/banner-conflicts/banner-conflict-format.js'

const INPUT_CLASS =
  'w-full rounded-lg border border-badger-200 bg-white px-2 py-1 text-sm text-gray-800 focus:border-badger-500 focus:outline-none'
const LABEL_CLASS = 'border border-badger-200 px-3 py-1.5 text-sm text-gray-700'
const VALUE_CLASS = 'border border-badger-200 px-3 py-1.5 text-sm font-semibold text-badger-800'
// Clip, not hidden: hidden would stop sticky column headers inside the box.
const ROUNDED_BOX = 'overflow-clip rounded-xl border border-badger-200'
const ROUNDED_TABLE = 'h-full w-full border-collapse border-hidden'

// Fields stored as YYYY-MM-DD; hired shows only its year on the sheet.
const DATE_FIELDS = {
  hired: (text) => (text || '').slice(0, 4),
  rankStartedOn: formatDate,
  tenureAwarded: formatDate,
  leaveStart: formatDate,
  leaveEnd: formatDate,
  sabbaticalStart: formatDate,
  sabbaticalEnd: formatDate,
  retiredOn: formatDate,
}

// Fields edited by picking one of a fixed set of values.
const CHOICE_FIELDS = {
  terminalDegree: [{ value: 'Yes', label: 'Yes' }, { value: 'No', label: 'No' }],
}

function reductionText(text) {
  if (!text) {
    return ''
  }

  return `${text} ${text === '1' ? 'year' : 'years'}`
}

// Fields picked from the values currently in use, sent with the record as `choices`.
// The saved value stays in the list even if no one else has it.
function listedChoices(listed, current) {
  const values = current && !listed.includes(current) ? [current, ...listed] : listed

  return [{ value: '', label: 'None' }, ...values.map((value) => ({ value, label: value }))]
}

function choicesFor(fieldKey, choices, current, reductionChoices) {
  if (fieldKey === 'tenureReduction') {
    return reductionChoices ?? null
  }

  if (CHOICE_FIELDS[fieldKey]) {
    return CHOICE_FIELDS[fieldKey]
  }

  return choices?.[fieldKey] ? listedChoices(choices[fieldKey], current) : null
}

function shownText(fieldKey, text) {
  if (fieldKey === 'tenureReduction') {
    return reductionText(text)
  }

  const format = DATE_FIELDS[fieldKey]

  return format ? format(text) : text
}

// Shown only when Banner has sent a value to revert to; until then the edit simply stands.
function CustomMarker({ fieldKey, label, customFields, bannerValues, onRevert, isReverting }) {
  const hasBannerValue = bannerValues?.[fieldKey] !== null && bannerValues?.[fieldKey] !== undefined

  if (!customFields?.includes(fieldKey) || !hasBannerValue) {
    return null
  }

  return (
    <span className="ml-2 inline-flex flex-wrap items-center gap-2 align-middle text-xs font-normal">
      <span className="rounded bg-orange-100 px-1.5 py-0.5 text-orange-800" title="Banner pulls do not change this value">
        Custom
      </span>
      <button
        type="button"
        disabled={isReverting}
        onClick={() => onRevert(fieldKey, label)}
        aria-label={`Revert ${label} to the Banner value`}
        className="cursor-pointer text-badger-600 underline disabled:cursor-not-allowed disabled:opacity-50"
      >
        Revert to Banner
      </button>
    </span>
  )
}

function RecordValue(props) {
  const { fieldKey, record, draft, isEditing, onChange, isMultiline = false, label, choices, reductionChoices } = props

  if (isEditing) {
    const inputProps = {
      'aria-label': label,
      value: draft[fieldKey] ?? '',
      onChange: (event) => onChange(fieldKey, event.target.value),
      maxLength: 2000,
      className: INPUT_CLASS,
    }

    if (isMultiline) {
      return <textarea rows={4} {...inputProps} />
    }

    const options = choicesFor(fieldKey, choices, record[fieldKey], reductionChoices)

    if (options) {
      return (
        <select {...inputProps} className={`${INPUT_CLASS} cursor-pointer`}>
          {options.map((choice) => <option key={choice.value} value={choice.value}>{choice.label}</option>)}
        </select>
      )
    }

    return <input type={DATE_FIELDS[fieldKey] ? 'date' : 'text'} {...inputProps} />
  }

  return (
    <span className={isMultiline ? 'whitespace-pre-line' : ''}>
      {shownText(fieldKey, record[fieldKey] ?? '')}
      <CustomMarker {...props} />
    </span>
  )
}

function RangePart({ fieldKey, label, prefix, ...cellProps }) {
  return (
    <td className={VALUE_CLASS}>
      <span className="flex items-center gap-2">
        <span className="w-8 shrink-0 text-xs font-normal text-gray-500">{prefix}</span>
        <span className="min-w-0 flex-1">
          <RecordValue fieldKey={fieldKey} label={`${label} ${prefix.toLowerCase()}`} {...cellProps} />
        </span>
      </span>
    </td>
  )
}

function RangeRows({ label, fieldKey, endKey, ...cellProps }) {
  return (
    <>
      <tr>
        <th scope="rowgroup" rowSpan={2} className={`${LABEL_CLASS} font-medium text-right`}>
          {label}
        </th>
        <RangePart fieldKey={fieldKey} label={label} prefix="From" {...cellProps} />
      </tr>
      <tr>
        <RangePart fieldKey={endKey} label={label} prefix="To" {...cellProps} />
      </tr>
    </>
  )
}

// A row with `text` is worked out from other fields and is never edited directly.
function RecordRow({ label, fieldKey, endKey, text, ...cellProps }) {
  if (endKey) {
    return <RangeRows label={label} fieldKey={fieldKey} endKey={endKey} {...cellProps} />
  }

  if (text !== undefined) {
    return (
      <tr>
        <th scope="row" className={`${LABEL_CLASS} font-medium text-right`}>
          {label}
        </th>
        <td className={`${VALUE_CLASS} w-48`}>{text}</td>
      </tr>
    )
  }

  return (
    <tr>
      <th scope="row" className={`${LABEL_CLASS} font-medium text-right`}>
        {label}
      </th>
      <td className={`${VALUE_CLASS} w-48`}>
        <RecordValue fieldKey={fieldKey} label={label} {...cellProps} />
      </td>
    </tr>
  )
}

function RecordTable({ caption, rows, ...cellProps }) {
  return (
    <div className={`${ROUNDED_BOX} self-start`}>
      <table className={ROUNDED_TABLE}>
        <caption className="sr-only">{caption}</caption>
        <tbody>
          {rows.map((row) => (
            <RecordRow
              key={row.key}
              label={row.label}
              fieldKey={row.key}
              endKey={row.endKey}
              text={row.text}
              {...cellProps}
            />
          ))}
        </tbody>
      </table>
    </div>
  )
}

export { ROUNDED_BOX, ROUNDED_TABLE, RecordTable, RecordValue }
