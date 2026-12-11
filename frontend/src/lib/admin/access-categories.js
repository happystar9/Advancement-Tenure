// Values match the categories the backend puts on each review in review_access_summary.py.
const ACCESS_CATEGORY_OPTIONS = [
  { value: 'shared', label: 'Shared in SharePoint' },
  { value: 'awaiting-aa', label: 'Waiting on Academic Affairs' },
  { value: 'problem', label: 'Sharing problems', isAlert: true },
  { value: 'flagged', label: 'Sent to Provost, access still open', isAlert: true },
  { value: 'ending-soon', label: 'Access ending in 30 days' },
  { value: 'ended', label: 'Access ended' },
]

const ACCESS_FILTER_OPTIONS = [
  { value: 'open', label: 'FET has access' },
  ...ACCESS_CATEGORY_OPTIONS,
]

function categoryLabel(value) {
  return ACCESS_FILTER_OPTIONS.find((option) => option.value === value)?.label ?? value
}

export { ACCESS_CATEGORY_OPTIONS, ACCESS_FILTER_OPTIONS, categoryLabel }
