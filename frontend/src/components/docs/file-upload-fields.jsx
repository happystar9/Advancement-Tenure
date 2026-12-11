import DestinationFolderSelect from './destination-folder-select.jsx'
import FileDropZone from './file-drop-zone.jsx'
import { FIELD_FOCUS } from './upload-styles.js'

const SELECT_CLASS =
  `cursor-pointer rounded-lg border border-badger-200 bg-white px-3.5 py-2.5 text-sm font-normal text-badger-800 ${FIELD_FOCUS}`

function FileUploadFields({
  allowedTypes,
  categories,
  categoryId,
  onCategoryChange,
  showFolderSelect,
  folderId,
  onFolderChange,
  folderOptions,
  folderName,
  onFolderNameChange,
  file,
  folderFiles,
  onSelect,
  onClear,
  isDisabled = false,
}) {
  return (
    <>
      {categories ? (
        <label className="grid gap-1.5 text-sm font-medium text-badger-700">
          Section
          <select value={categoryId} onChange={onCategoryChange} className={SELECT_CLASS}>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </label>
      ) : null}

      {showFolderSelect ? (
        <DestinationFolderSelect
          folderId={folderId}
          onFolderChange={onFolderChange}
          folderOptions={folderOptions}
          folderName={folderName}
          onFolderNameChange={onFolderNameChange}
        />
      ) : null}

      <FileDropZone
        allowedTypes={allowedTypes}
        file={file}
        folderFiles={folderFiles}
        onSelect={onSelect}
        onClear={onClear}
        disabled={isDisabled}
      />
    </>
  )
}

export default FileUploadFields
