import { DossierFileRow } from '../dossier/explorer/dossier-file-row.jsx'

function DossierFileList({ title, items, isLoading, hasError, emptyLabel, onDelete, maxHeightClass = 'max-h-48' }) {
  return (
    <div className="mt-4">
      <h4 className="text-sm font-semibold text-badger-800">
        {title}{isLoading ? '' : ` (${items.length})`}
      </h4>

      {isLoading ? <p className="mt-2 text-xs text-gray-500">Loading files...</p> : null}

      {!isLoading && hasError ? <p className="mt-2 text-xs text-red-700">Could not load this dossier.</p> : null}

      {!isLoading && !hasError && items.length === 0 ? (
        <p className="mt-2 text-xs text-gray-500">{emptyLabel}</p>
      ) : null}

      {items.length > 0 ? (
        <ul className={`mt-2 ${maxHeightClass} overflow-y-auto rounded-xl border border-badger-100`}>
          {items.map((item, index) => (
            <DossierFileRow key={item.id} item={item} isFirst={index === 0} onDelete={onDelete} />
          ))}
        </ul>
      ) : null}
    </div>
  )
}

export default DossierFileList
