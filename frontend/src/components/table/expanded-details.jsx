import DetailChip from './detail-chip.jsx'

const EXPAND_FIELDS = [
  { key: 'chair', label: 'Dept. Chair' },
  { key: 'fetLead', label: 'FET lead' },
  { key: 'fetTeam', label: 'FET' },
  { key: 'dean', label: 'Dean' },
  { key: 'nextStep', label: 'Next step' },
  { key: 'lastReviewType', label: 'Last review' },
  { key: 'lastReviewWhen', label: 'When' },
]

function ExpandedDetails({ row, expandActions = [] }) {
  return (
    <div className="flex flex-wrap items-end gap-6">
      {EXPAND_FIELDS.map((field) => (
        <DetailChip key={field.key} label={field.label} value={row[field.key]} hideEmpty />
      ))}
      {expandActions.map((action) => (
        <button
          key={action.label}
          type="button"
          onClick={(event) => {
            event.stopPropagation()
            action.onClick(row)
          }}
          className="cursor-pointer text-xs text-badger-600 underline underline-offset-2 hover:text-orange-700"
        >
          {action.label}
        </button>
      ))}
    </div>
  )
}

export default ExpandedDetails
