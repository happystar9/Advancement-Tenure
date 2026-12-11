import { DossierTreeContext } from '../../../hooks/dossier/use-dossier-tree.js'

function DossierTreeProvider({
  onAdd,
  onDeleteDoc,
  onDeleteFolder,
  actionLabel = 'Upload',
  isSingleFile = false,
  onDrop,
  showSample = true,
  nestedStartsOpen = false,
  highlightFiles = false,
  audience = 'faculty',
  children,
}) {
  const options = {
    onAdd,
    onDeleteDoc,
    onDeleteFolder,
    actionLabel,
    isSingleFile,
    onDrop,
    showSample,
    nestedStartsOpen,
    highlightFiles,
    audience,
  }

  return <DossierTreeContext.Provider value={options}>{children}</DossierTreeContext.Provider>
}

export default DossierTreeProvider
