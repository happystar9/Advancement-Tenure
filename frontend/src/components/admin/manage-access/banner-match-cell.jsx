import { Link } from 'react-router-dom'
import Pill from '../../pill.jsx'

const BANNER_CONFLICTS_PATH = '/home?view=banner-conflicts'

function bannerText(row) {
  if (row.banner.value) {
    return `Banner: ${row.roleLabel} of ${row.banner.value}`
  }

  return `Banner: not a ${row.roleLabel.toLowerCase()}`
}

function BannerMatchCell({ row }) {
  if (!row.banner) {
    return '—'
  }

  if (row.banner.status === 'not_pulled') {
    return <Pill>Not pulled yet</Pill>
  }

  if (row.banner.status === 'matches') {
    return <Pill tone="green">Matches Banner</Pill>
  }

  return (
    <span className="flex flex-col items-start gap-1">
      <Pill tone="orangeStrong">Differs from Banner</Pill>
      <span className="text-[11px] text-orange-800">{bannerText(row)}</span>
      {row.banner.hasOpenConflict ? (
        <Link to={BANNER_CONFLICTS_PATH} className="cursor-pointer text-[11px] font-medium text-badger-700 underline">
          Open in Banner Conflicts
        </Link>
      ) : null}
    </span>
  )
}

export default BannerMatchCell
