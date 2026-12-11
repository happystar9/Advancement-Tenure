import InlineActions from '../../inline-actions.jsx'

function LetterRow({
  record,
  uploadedAt,
  onViewFile,
  children,
  empty = null,
  canManage = false,
  isWorking = false,
  onReplace,
  onDelete,
  titleAction = null,
}) {
  const uploadedBy = record?.uploadedBy
  const meta = [uploadedBy ? `By ${uploadedBy}` : '', uploadedAt].filter(Boolean).join(' · ')

  return (
    <div className="bg-white px-3 py-1.5">
      <div className="flex min-h-12 items-center justify-between gap-3 text-sm">
        <div className="min-w-0 flex-1">
          {empty ? (
            <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
              {empty}
              {titleAction}
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-baseline gap-x-6 gap-y-1">
                <span className="text-sm font-medium text-badger-800">
                  Letter of recommendation
                </span>
                {titleAction}
              </div>
              {meta ? (
                <span className="mt-0.5 block text-xs text-gray-500">{meta}</span>
              ) : null}
            </>
          )}
          {children}
        </div>
        {empty ? null : (
          <InlineActions
            label="Letter of recommendation actions"
            shouldStopPropagation
            actions={[
              { label: 'View', onClick: () => onViewFile(record.docId) },
              canManage && { label: 'Replace', onClick: onReplace, isDisabled: isWorking },
              canManage && { label: 'Delete', onClick: onDelete, tone: 'danger', isDisabled: isWorking },
            ]}
          />
        )}
      </div>
    </div>
  )
}

export default LetterRow
