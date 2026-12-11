import { formatDate } from '../../../lib/format-date.js'
import ConfirmDialog from '../../confirm-dialog.jsx'
import ReturnMessageList from './return-message-list.jsx'

function ReturnedDossierDialog({ messages = [], editDue, onClose, onOpenDossier }) {
  const dueLabel = formatDate(editDue, { empty: '' })

  return (
    <ConfirmDialog
      title="Academic Affairs returned your dossier"
      message="Academic Affairs reviewed your dossier and needs a few changes before it goes to your Faculty Evaluation Team."
      confirmLabel="Go to dossier"
      cancelLabel="Close"
      onClose={onClose}
      onConfirm={onOpenDossier}
    >
      <ReturnMessageList messages={messages} className="mt-3" />
      <p className="mt-3 text-sm text-gray-600">
        {dueLabel
          ? `Make the changes and send it back to Academic Affairs by ${dueLabel}.`
          : 'Make the changes and send it back to Academic Affairs.'}
      </p>
    </ConfirmDialog>
  )
}

export default ReturnedDossierDialog
