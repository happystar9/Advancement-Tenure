import { FacultyDrillIn } from '../../landing/faculty-overview-back.jsx'
import useDossier from '../../../hooks/dossier/use-dossier.js'
import DossierWalkGroup from './dossier-walk-group.jsx'
import ProgressBar from '../../progress-bar.jsx'
import { ACTION_PLAN_GROUP, categoriesForGroup, hasActionPlanFiles } from '../../../lib/dossier/dossier-walk-groups.js'

function DossierActionPlan({ facultyId }) {
  const { categories, isLoading, hasError } = useDossier(facultyId)
  const sections = categoriesForGroup(ACTION_PLAN_GROUP, categories)
  const hasPlan = hasActionPlanFiles(categories)

  if (!facultyId) {
    return (
      <FacultyDrillIn>
        <h1 className="text-lg font-semibold text-badger-800">Action Plan</h1>
      </FacultyDrillIn>
    )
  }

  if (isLoading) {
    return (
      <FacultyDrillIn>
        <p className="text-sm text-gray-500">Loading dossier...</p>
        <ProgressBar isActive label="Loading dossier" className="mt-2 w-full" />
      </FacultyDrillIn>
    )
  }

  if (hasError) {
    return (
      <FacultyDrillIn>
        <p className="text-sm text-red-700">Could not load dossier.</p>
      </FacultyDrillIn>
    )
  }

  return (
    <FacultyDrillIn>
      <h1 className="text-lg font-semibold text-badger-800">Action Plan</h1>
      {hasPlan ? (
        <DossierWalkGroup
          group={ACTION_PLAN_GROUP}
          categories={sections}
          className="mt-6"
        />
      ) : (
        <p className="mt-6 text-sm text-gray-500">No action plan on file.</p>
      )}
    </FacultyDrillIn>
  )
}

export default DossierActionPlan
