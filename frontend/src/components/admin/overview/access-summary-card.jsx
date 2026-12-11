import { ACCESS_CATEGORY_OPTIONS } from '../../../lib/admin/access-categories.js'
import CountListCard from './count-list-card.jsx'

const VIEW = 'access'

function AccessSummaryCard({ summary, onNavigate }) {
  function open(filters) {
    return function openFiltered() {
      onNavigate(VIEW, filters)
    }
  }

  const rows = ACCESS_CATEGORY_OPTIONS.map((category) => ({
    key: category.value,
    label: category.label,
    count: summary?.[category.value],
    isAlert: category.isAlert && summary?.[category.value] > 0,
    onClick: open({ status: category.value }),
  }))

  return (
    <CountListCard
      title="Sharepoint Access"
      text={"Reviews where the FET can open the candidate's dossier."}
      count={summary?.open}
      rows={rows}
      hasLoaded={Boolean(summary)}
      onOpen={open({})}
    />
  )
}

export default AccessSummaryCard
