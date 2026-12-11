import ConfirmDialog from '../../confirm-dialog.jsx'
import useAsyncAction from '../../../hooks/use-async-action.js'
import { formatRoleLabel } from '../../../lib/role/format-role-label.js'

function KeptRolesNote({ keptRoles }) {
  if (keptRoles.length === 0) {
    return (
      <p className="mt-3 rounded-lg bg-orange-50 px-3 py-2 text-sm text-orange-800">
        This is their only role. They will no longer be able to sign in.
      </p>
    )
  }

  return (
    <p className="mt-3 text-sm text-gray-600">
      They will keep: {keptRoles.map(formatRoleLabel).join(', ')}.
    </p>
  )
}

function BannerStillListsNote({ row }) {
  if (row.banner?.status !== 'matches') {
    return null
  }

  return (
    <div role="status" className="mt-3 rounded-lg bg-orange-50 px-3 py-2 text-sm text-orange-800">
      <p className="font-semibold">This will differ from Banner.</p>
      <p>
        Banner lists {row.name} as {row.roleLabel} of {row.place}. Banner pulls will leave your choice alone,
        and this page will flag it until it matches Banner.
      </p>
    </div>
  )
}

function dialogTitle(row) {
  if (row.source === 'office') {
    return `End ${row.name}'s term as ${row.roleLabel} of ${row.place}?`
  }

  return `Revoke ${row.roleLabel} from ${row.name}?`
}

function RevokeAccessDialog({ row, onRevoke, onClose }) {
  const { run, isPending, errorMessage } = useAsyncAction(onRevoke, 'Could not revoke access')
  const confirmLabel = row.source === 'office' ? 'End term' : `Revoke ${row.roleLabel}`

  async function confirm() {
    const { isOk } = await run(row)

    if (isOk) {
      onClose()
    }
  }

  return (
    <ConfirmDialog
      title={dialogTitle(row)}
      confirmLabel={confirmLabel}
      pendingLabel="Revoking..."
      tone="danger"
      isPending={isPending}
      errorMessage={errorMessage}
      onClose={onClose}
      onConfirm={confirm}
    >
      <KeptRolesNote keptRoles={row.keptRoles ?? []} />
      <BannerStillListsNote row={row} />
    </ConfirmDialog>
  )
}

export default RevokeAccessDialog
