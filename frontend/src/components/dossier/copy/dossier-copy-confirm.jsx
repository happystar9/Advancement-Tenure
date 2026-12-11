function renamedLines(lines) {
  return lines.filter(function hasRename(line) {
    return Boolean(line.renamedFrom)
  })
}

function DossierCopyConfirm({ lines, replacesLetter }) {
  const conflicts = renamedLines(lines)

  return (
    <div className="mt-3">
      {replacesLetter ? (
        <p className="text-sm text-gray-600">
          The current Letter of Application will be replaced.
        </p>
      ) : null}
      {conflicts.length > 0 ? (
        <p className={`text-sm font-medium text-orange-800 ${replacesLetter ? 'mt-3' : ''}`}>
          {conflicts.length === 1
            ? 'A file you are trying to copy has the same name as a file already in the current dossier. This file you are trying to copy will be renamed to its file name plus a number.'
            : `${conflicts.length} items use names that are already in this dossier. Those copies will be renamed.`}
        </p>
      ) : null}
      <ul className={`max-h-80 overflow-y-auto rounded-xl border border-badger-100 ${replacesLetter || conflicts.length > 0 ? 'mt-3' : ''}`}>
        {lines.map(function renderLine(line, index) {
          return (
            <li key={line.id} className={index === 0 ? 'px-3 py-2' : 'border-t border-badger-100 px-3 py-2'}>
              <p className="text-sm text-badger-800">{line.path}</p>
              {line.renamedFrom ? (
                <p className="mt-1 text-xs font-medium text-orange-800">
                  {line.renamedFrom} is already in this dossier. This copy will be named {line.name}.
                </p>
              ) : null}
            </li>
          )
        })}
      </ul>
    </div>
  )
}

export default DossierCopyConfirm
