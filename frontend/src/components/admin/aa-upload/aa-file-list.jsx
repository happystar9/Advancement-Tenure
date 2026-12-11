import DossierFileList from '../../docs/dossier-file-list.jsx'

function folderItems(folder) {
  return [...(folder.items ?? []), ...(folder.folders ?? []).flatMap(folderItems)]
}

function sectionItems(categories, categoryName) {
  const category = categories.find((item) => item.name === categoryName)

  return category ? folderItems(category) : []
}

function AaFileList({ section, categories, isLoading, hasError, onDelete }) {
  return (
    <DossierFileList
      title={`In ${section.category}`}
      items={sectionItems(categories, section.category)}
      isLoading={isLoading}
      hasError={hasError}
      emptyLabel={`No files in ${section.category} yet.`}
      onDelete={onDelete}
      maxHeightClass="max-h-64"
    />
  )
}

export default AaFileList
