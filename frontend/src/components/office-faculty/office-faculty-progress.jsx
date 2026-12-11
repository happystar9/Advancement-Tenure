import useFacultyFetTeam from '../../hooks/office-faculty/use-faculty-fet-team.js'
import FetTeamProgress from '../fet-progress/fet-team-progress.jsx'

function OfficeFacultyProgress({ facultyId, viewer }) {
  const { team, isLoading, hasError } = useFacultyFetTeam(facultyId, viewer)

  if (hasError) {
    return <p role="status" className="text-sm text-red-700">Could not load this faculty member's reviews.</p>
  }

  if (!team && !isLoading) {
    return (
      <p role="status" className="text-sm text-gray-500">
        This faculty member has no FET review on file, so there is no review progress to show.
      </p>
    )
  }

  return <FetTeamProgress team={team} viewer={viewer} isLoading={isLoading} />
}

export default OfficeFacultyProgress
