import { useEffect, useRef } from 'react'
import {
  isCategoryChecked,
  isCategoryPartial,
  isFolderChecked,
  isFolderPartial,
} from '../../../lib/dossier/copy/copy-selection.js'

function CopyCheck({ checked, indeterminate, disabled, onChange, label }) {
  const inputRef = useRef(null)

  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.indeterminate = Boolean(indeterminate) && !checked
    }
  }, [checked, indeterminate])

  return (
    <label className={`flex items-center gap-2 py-1 ${disabled ? 'cursor-not-allowed opacity-60' : 'cursor-pointer'}`}>
      <input
        ref={inputRef}
        type="checkbox"
        checked={checked}
        disabled={disabled}
        onChange={onChange}
        className="cursor-pointer disabled:cursor-not-allowed"
      />
      <span className="min-w-0 text-sm text-badger-800">{label}</span>
    </label>
  )
}

function CopyChildren({ node, selection, onToggleFolder, onToggleDoc }) {
  return (
    <ul className="pl-6">
      {(node.folders ?? []).map(function renderFolder(child) {
        return (
          <CopyFolder
            key={child.id}
            folder={child}
            selection={selection}
            onToggleFolder={onToggleFolder}
            onToggleDoc={onToggleDoc}
          />
        )
      })}
      {(node.items ?? []).map(function renderDoc(item) {
        return (
          <li key={item.id}>
            <CopyCheck
              label={item.name}
              checked={selection.docIds.includes(item.id)}
              onChange={() => onToggleDoc(item.id)}
            />
          </li>
        )
      })}
    </ul>
  )
}

function CopyFolder({ folder, selection, onToggleFolder, onToggleDoc }) {
  return (
    <li>
      <CopyCheck
        label={folder.name}
        checked={isFolderChecked(folder, selection)}
        indeterminate={isFolderPartial(folder, selection)}
        onChange={() => onToggleFolder(folder)}
      />
      <CopyChildren node={folder} selection={selection} onToggleFolder={onToggleFolder} onToggleDoc={onToggleDoc} />
    </li>
  )
}

function DossierCopyTree({ rows, selection, onToggleCategory, onToggleFolder, onToggleDoc }) {
  return (
    <ul className="mt-3 max-h-80 overflow-y-auto rounded-xl border border-badger-100">
      {rows.map(function renderCategory(category, index) {
        return (
          <li key={category.id} className={index === 0 ? 'px-3 py-2' : 'border-t border-badger-100 px-3 py-2'}>
            <CopyCheck
              label={category.displayName}
              checked={isCategoryChecked(category, selection)}
              indeterminate={isCategoryPartial(category, selection)}
              disabled={!category.hasContent}
              onChange={() => onToggleCategory(category)}
            />
            {category.hasContent ? (
              <CopyChildren
                node={category}
                selection={selection}
                onToggleFolder={onToggleFolder}
                onToggleDoc={onToggleDoc}
              />
            ) : (
              <p className="pb-1 pl-6 text-xs text-gray-500">Nothing to copy</p>
            )}
          </li>
        )
      })}
    </ul>
  )
}

export default DossierCopyTree
