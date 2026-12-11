import CheckIcon from '../../icons/check-icon.jsx'
import Pill from '../../pill.jsx'

function ResponseStatusBadge({ item }) {
  if (item?.isSubmitted) {
    return (
      <Pill tone="greenSoft" hasRing icon={<CheckIcon />} className="shrink-0">
        Submitted
      </Pill>
    )
  }

  if (item) {
    return <Pill tone="badgerSoft" hasRing className="shrink-0">Draft</Pill>
  }

  return <Pill tone="yellow" hasRing className="shrink-0">Not submitted</Pill>
}

export default ResponseStatusBadge
