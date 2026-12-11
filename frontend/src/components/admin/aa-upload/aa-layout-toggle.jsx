import SegmentedToggle from '../../segmented-toggle.jsx'

const ALL_FACULTY_LAYOUT = 'all-faculty'

function needsLabel(section) {
  return section.isOptional ? 'Current reviews' : 'Needs upload'
}

// Switches between the faculty who still need something and every faculty member.
function AaLayoutToggle({ section, needsText, isAllFaculty, onChange }) {
  const options = [
    { id: 'needs', label: needsText || needsLabel(section) },
    { id: ALL_FACULTY_LAYOUT, label: 'All faculty' },
  ]

  return (
    <SegmentedToggle
      ariaLabel="Faculty shown"
      size="sm"
      options={options}
      value={isAllFaculty ? ALL_FACULTY_LAYOUT : 'needs'}
      onChange={(id) => onChange(id === ALL_FACULTY_LAYOUT)}
    />
  )
}

export { ALL_FACULTY_LAYOUT }
export default AaLayoutToggle
