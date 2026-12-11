import { addDossierDoc, uploadDossierFolder } from '../../api/dossiers.js'

function looseFilesLabel(files) {
  return files.length === 1 ? `"${files[0].name}"` : `${files.length} loose files`
}

function mixedUploadSteps(facultyId, payload, viewer) {
  const { categoryId, folderId, folders, files } = payload

  const steps = folders.map((folder) => ({
    label: `folder "${folder.name}"`,
    count: folder.files.length,
    run: () => uploadDossierFolder(
      facultyId,
      { categoryId, parentFolderId: folderId, files: folder.files },
      viewer,
    ),
  }))

  if (files.length > 0) {
    steps.push({
      label: looseFilesLabel(files),
      count: files.length,
      run: () => addDossierDoc(facultyId, { categoryId, folderId, files }, viewer),
    })
  }

  return steps
}

// Each folder and the loose files upload separately, so one failure does not stop the rest.
async function saveMixedUpload(facultyId, payload, viewer) {
  const failures = []
  let savedCount = 0

  for (const step of mixedUploadSteps(facultyId, payload, viewer)) {
    try {
      await step.run()
      savedCount += step.count
    } catch (error) {
      failures.push(`${step.label} (${error?.message || 'upload failed'})`)
    }
  }

  return { savedCount, failures }
}

export default saveMixedUpload
