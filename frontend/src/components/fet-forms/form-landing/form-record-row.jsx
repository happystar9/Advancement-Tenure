import FormStatusPill from './form-status-pill.jsx'
import { TEXT_BUTTON } from '../../button-styles.js'

function FormRecordRow({
  as: Tag = 'div',
  className,
  title,
  meta,
  details = null,
  record,
  actionLabel,
  actionClassName = TEXT_BUTTON,
  onAction,
  actions = null,
}) {
  return (
    <Tag className={className}>
      <span className="min-w-0">
        <span className="block truncate text-sm text-badger-800">{title}</span>
        <span className="mt-1 block text-[11px] text-gray-500">{meta}</span>
        {details}
      </span>
      <span className="flex shrink-0 items-center gap-4">
        <FormStatusPill record={record} />
        <button type="button" onClick={onAction} className={actionClassName}>
          {actionLabel}
        </button>
        {actions}
      </span>
    </Tag>
  )
}

export default FormRecordRow
