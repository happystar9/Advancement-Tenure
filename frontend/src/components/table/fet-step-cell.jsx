import InfoButton from '../info-button.jsx'
import fetStepLabel from '../../lib/table/fet-step-label.js'

function statusClass(item) {
  if (item.isCurrent) {
    return 'text-orange-800'
  }

  if (item.status === 'Done') {
    return 'text-green-700'
  }

  return 'text-gray-600'
}

function FetProgressList({ items }) {
  return (
    <ul className="grid gap-2">
      {items.map((item) => (
        <li key={item.id}>
          <p className="text-xs font-semibold text-badger-800">
            {item.label}
            {item.isCurrent ? ' (current)' : ''}
          </p>
          <p className={`text-xs ${statusClass(item)}`}>
            {item.status}
            {item.detail ? ` · ${item.detail}` : ''}
          </p>
        </li>
      ))}
    </ul>
  )
}

function FetStepCell({ row }) {
  const items = row.fetProgress ?? []
  const currentStep = fetStepLabel(items, row.currentStep)

  return (
    <span
      className="flex min-w-0 flex-wrap items-center gap-x-2 gap-y-1"
      onClick={(event) => event.stopPropagation()}
    >
      <span>{currentStep}</span>
      <InfoButton
        label="FET progress"
        title="FET progress"
        text={`Current step: ${currentStep}`}
        panelClassName="w-80"
      >
        <FetProgressList items={items} />
      </InfoButton>
    </span>
  )
}

export default FetStepCell
