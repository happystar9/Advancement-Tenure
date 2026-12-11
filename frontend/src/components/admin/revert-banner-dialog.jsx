import ConfirmDialog from '../confirm-dialog.jsx'
import { formatDate } from '../../lib/admin/banner-conflicts/banner-conflict-format.js'

const DATE_KEYS = new Set(['hired', 'rankStartedOn', 'tenureAwarded'])

function shownValue(fieldKey, text) {
  if (!text) {
    return 'Blank'
  }

  return DATE_KEYS.has(fieldKey) ? formatDate(text) : text
}

function ValueRow({ label, value, isHighlighted = false }) {
  return (
    <div className="flex items-baseline justify-between gap-4 px-3 py-2">
      <dt className="text-xs font-semibold uppercase tracking-wide text-gray-500">{label}</dt>
      <dd className={`text-sm font-semibold ${isHighlighted ? 'text-badger-800' : 'text-gray-700'}`}>{value}</dd>
    </div>
  )
}

function RevertBannerDialog({
  target,
  currentValue,
  bannerValue,
  revert,
  onClose,
  title = `Revert ${target.label.toLowerCase()} to Banner?`,
  confirmLabel = 'Revert to Banner',
  pendingLabel = 'Reverting...',
}) {
  function confirm() {
    revert.mutate(target.fieldKey, { onSuccess: onClose })
  }

  return (
    <ConfirmDialog
      title={title}
      confirmLabel={confirmLabel}
      pendingLabel={pendingLabel}
      isPending={revert.isPending}
      errorMessage={revert.isError ? revert.error.message : ''}
      onClose={onClose}
      onConfirm={confirm}
    >
      <div className="grid gap-4">
        <dl className="divide-y divide-badger-100 rounded-lg border border-badger-200">
          <ValueRow label="Current value" value={shownValue(target.fieldKey, currentValue)} />
          <ValueRow label="Banner value" value={shownValue(target.fieldKey, bannerValue)} isHighlighted />
        </dl>
        <p className="text-sm text-gray-600">
          The field stops being custom, so future Banner pulls will update it again.
        </p>
      </div>
    </ConfirmDialog>
  )
}

export default RevertBannerDialog
