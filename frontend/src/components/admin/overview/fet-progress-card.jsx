import { FET_GROUPS } from '../../../lib/table/fet-groups.js'
import CountListCard from './count-list-card.jsx'

const VIEW = 'fet-progress'

function FetProgressCard({
  count,
  groupCounts,
  behindCount,
  onNavigate,
  title = 'Review Progress',
  text = 'Faculty Evaluation Teams by progress.',
}) {
  function open(filters) {
    return function openFiltered() {
      onNavigate(VIEW, filters)
    }
  }

  const rows = [
    ...FET_GROUPS.map((group) => ({
      key: group.id,
      label: group.label,
      count: groupCounts?.[group.id],
      onClick: open({ group: group.id }),
    })),
    {
      key: 'behind',
      label: 'Behind schedule',
      count: behindCount,
      isAlert: behindCount > 0,
      onClick: open({ pace: 'Behind' }),
    },
  ]

  return (
    <CountListCard
      title={title}
      text={text}
      count={count}
      rows={rows}
      hasLoaded={Boolean(groupCounts)}
      onOpen={open({})}
    />
  )
}

export default FetProgressCard
