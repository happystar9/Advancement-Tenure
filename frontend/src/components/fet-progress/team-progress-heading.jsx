import { displayReviewType } from '../../lib/dossier/review-label.js'

function TeamProgressHeading({ team, fallbackTitle, note = '' }) {
  return (
    <div className="px-1">
      <h1 className="text-2xl font-bold text-badger-800">{team.faculty || fallbackTitle}</h1>
      <p className="mt-1 text-sm text-gray-600">
        {[displayReviewType(team), team.department, team.division].filter(Boolean).join(' · ')}
      </p>
      {note ? <p className="mt-2 text-xs text-gray-500">{note}</p> : null}
    </div>
  )
}

function TeamNotFound({ isLoading, message }) {
  return (
    <p role="status" className="text-sm text-gray-500">
      {isLoading ? 'Loading team...' : message}
    </p>
  )
}

export { TeamNotFound }
export default TeamProgressHeading
