import { reviewLabel } from '../../../lib/dossier/review-label.js'
import SelectAllCheckbox from '../../table/select-all-checkbox.jsx'
import { ACCESS_FILTER_OPTIONS } from '../../../lib/admin/access-categories.js'
import { ReviewPill, SelectBox, TeamText } from './access-cells.jsx'
import { statusLabel } from '../../../lib/admin/review-access/access-labels.js'

function shortDate(value) {
  return new Date(value).toLocaleDateString()
}

function accessEndsText(review) {
  const open = review.members.filter((member) => member.isOpen && member.accessEndsAt)

  if (open.length > 0) {
    const earliest = open.map((member) => member.accessEndsAt).sort()[0]

    return `Open until ${shortDate(earliest)}`
  }

  const ended = review.members.map((member) => member.accessEndsAt).filter(Boolean).sort()

  return ended.length > 0 ? `Ended ${shortDate(ended[ended.length - 1])}` : 'Not granted yet'
}

function accessColumns(selection, visibleCount) {
  return [
    {
      key: 'select',
      label: 'Select',
      header: <SelectAllCheckbox selection={selection} visibleCount={visibleCount} />,
      isSortable: false,
      headerClass: 'w-14',
      value: (review) => <SelectBox review={review} selection={selection} />,
    },
    { key: 'name', label: 'Candidate', isName: true, hasPhoto: false, isSortable: false },
    {
      key: 'review',
      label: 'Review',
      isSortable: false,
      value: (review) => <ReviewPill label={reviewLabel(review.reviewType, review.targetRank)} />,
    },
    { key: 'status', label: 'Status', isSortable: false, value: statusLabel },
    {
      key: 'team',
      label: 'Team',
      isSortable: false,
      value: (review) => <TeamText review={review} />,
    },
    { key: 'ends', label: 'Access ends', isSortable: false, value: accessEndsText },
  ]
}

const ACCESS_FILTERS = [
  { type: 'search', placeholder: 'Search candidate or member...' },
  { type: 'select', key: 'status', label: 'Access status', emptyLabel: 'All statuses', options: ACCESS_FILTER_OPTIONS },
  { type: 'select', key: 'type', label: 'Review type', emptyLabel: 'All review types' },
]

function reviewTypeOptions(reviews) {
  const types = [...new Set(reviews.map((review) => review.reviewType).filter(Boolean))]

  return types.map((type) => ({ value: type, label: reviewLabel(type) })).sort((a, b) => a.label.localeCompare(b.label))
}

export { ACCESS_FILTERS, accessColumns, reviewTypeOptions }
