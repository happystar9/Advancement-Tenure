import useConfirmAction from '../../../hooks/use-confirm-action.js'
import ConfirmDialog from '../../confirm-dialog.jsx'
import InlineActions from '../../inline-actions.jsx'

function deleteMessage(kind, name) {
  if (kind === 'folder') {
    return `Delete ${name}? This removes the folder and everything inside it.`
  }

  return `Delete ${name}? This removes the file from the dossier.`
}

function DossierRowActions({
  name,
  kind,
  label,
  canPreview = false,
  canDownload = false,
  canDelete = false,
  onPreview,
  onDownload,
  onDelete,
}) {
  const deleteConfirm = useConfirmAction(onDelete, 'Could not delete this item.')
  const hasActions = canPreview || canDownload || canDelete

  if (!hasActions) {
    return null
  }

  const actions = [
    canPreview && { label: 'Preview', onClick: onPreview },
    canDownload && { label: 'Download', onClick: onDownload },
    canDelete && { label: 'Delete', tone: 'danger', onClick: deleteConfirm.open },
  ]

  return (
    <>
      <div onClickCapture={(event) => event.preventDefault()}>
        <InlineActions label={label} actions={actions} shouldStopPropagation />
      </div>
      {deleteConfirm.isOpen ? (
        <div
          onMouseDown={(event) => event.stopPropagation()}
          onClick={(event) => event.stopPropagation()}
        >
          <ConfirmDialog
            title={kind === 'folder' ? 'Delete folder' : 'Delete file'}
            message={deleteMessage(kind, name)}
            confirmLabel="Delete"
            pendingLabel="Deleting..."
            tone="danger"
            isPending={deleteConfirm.isPending}
            errorMessage={deleteConfirm.errorMessage}
            onClose={deleteConfirm.close}
            onConfirm={() => deleteConfirm.confirm()}
          />
        </div>
      ) : null}
    </>
  )
}

export default DossierRowActions
