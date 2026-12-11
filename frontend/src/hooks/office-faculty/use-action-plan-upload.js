import { useQueryClient } from '@tanstack/react-query'
import { addDossierDoc } from '../../api/dossiers.js'
import { actionPlanCategory } from '../../lib/office-faculty/action-plan-folders.js'

const MISSING_FOLDER_ERROR = 'Could not find the Action Plan folder for this faculty member.'

function useActionPlanUpload(viewer) {
  const client = useQueryClient()

  return async function uploadActionPlan({ facultyId, files, categories }) {
    const category = actionPlanCategory(categories)

    if (!category) {
      throw new Error(MISSING_FOLDER_ERROR)
    }

    await addDossierDoc(facultyId, { files, categoryId: category.id }, viewer)
    await client.invalidateQueries({ queryKey: ['table-data'] })
  }
}

export default useActionPlanUpload
