import SegmentedToggle from '../../segmented-toggle.jsx'

// firstLabel names the main view, e.g. "Packet" on the forward-to-Provost screen.
function FacultyViewToggle({ view, onChange, firstLabel = 'Dossier' }) {
  const views = [
    { id: 'dossier', label: firstLabel },
    { id: 'record', label: 'Tenure record' },
  ]

  return <SegmentedToggle ariaLabel="Faculty view" options={views} value={view} onChange={onChange} />
}

export default FacultyViewToggle
