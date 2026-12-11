import { formatDate } from '../../lib/format-date.js'
import Pill from '../pill.jsx'

function fileCountLabel(count) {
  return count === 1 ? '1 file uploaded' : `${count} files uploaded`
}

// Faculty in a review with no MOU/LOA still need one; everyone else simply has none.
function MouUploadedCell({ row, isInReview }) {
  const count = row.mouFileCount ?? 0

  if (count === 0) {
    return isInReview ? <Pill tone="orangeStrong">No File Uploaded</Pill> : <span className="text-gray-500">None</span>
  }

  return (
    <div className="flex flex-col">
      <span>{formatDate(row.mouUploadedAt)}</span>
      <span className="text-xs text-gray-500">{fileCountLabel(count)}</span>
    </div>
  )
}

export default MouUploadedCell
