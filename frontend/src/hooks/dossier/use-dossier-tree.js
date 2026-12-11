import { createContext, useContext } from 'react'

const DEFAULT_TREE_OPTIONS = {
  onAdd: undefined,
  onDeleteDoc: undefined,
  onDeleteFolder: undefined,
  actionLabel: 'Upload',
  isSingleFile: false,
  onDrop: undefined,
  showSample: true,
  nestedStartsOpen: false,
  highlightFiles: false,
  audience: 'faculty',
}

const DossierTreeContext = createContext(DEFAULT_TREE_OPTIONS)

function useDossierTree() {
  return useContext(DossierTreeContext)
}

export { DossierTreeContext, useDossierTree }
