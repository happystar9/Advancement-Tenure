import useDocActions from '../../hooks/docs/use-doc-actions.js'

function FileActions({ item }) {
  const { previewDoc, downloadDoc } = useDocActions()

  return (
    <div className="flex flex-wrap justify-self-start gap-2 sm:justify-self-end">
      {item.canPreview ? (
        <button
          type="button"
          onClick={() => previewDoc(item.id)}
          className="cursor-pointer rounded-lg border border-badger-200 bg-white px-3 py-1.5 text-xs font-medium text-badger-700 hover:bg-badger-50"
        >
          Preview
        </button>
      ) : null}
      <button
        type="button"
        onClick={() => downloadDoc(item.id, item.name)}
        className="cursor-pointer rounded-lg border border-badger-200 bg-white px-3 py-1.5 text-xs font-medium text-badger-700 hover:bg-badger-50"
      >
        Download
      </button>
    </div>
  )
}

export default FileActions
