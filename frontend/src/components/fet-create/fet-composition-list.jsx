import { CheckIcon, CrossIcon } from './fet-icons.jsx'

// A warning is a recommendation the team can be saved without.
function ruleTone(rule) {
  if (rule.pass) {
    return 'text-green-700'
  }

  return rule.isWarning ? 'text-amber-700' : 'text-red-700'
}

function ruleStatus(rule) {
  if (rule.pass) {
    return '(met)'
  }

  return rule.isWarning ? '(recommended, not required)' : '(not met)'
}

function FetCompositionList({ rules }) {
  return (
    <ul aria-label="Team requirements" className="grid gap-x-6 gap-y-1 text-xs font-semibold sm:grid-cols-2">
      {rules.map((rule) => (
        <li key={rule.id} className={`flex items-center gap-1.5 ${ruleTone(rule)}`}>
          {rule.pass ? <CheckIcon /> : <CrossIcon />}
          <span>{rule.label}</span>
          <span className="sr-only">{ruleStatus(rule)}</span>
        </li>
      ))}
    </ul>
  )
}

export default FetCompositionList
