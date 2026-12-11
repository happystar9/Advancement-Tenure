import { useState } from 'react'
import { formatDate } from '../../../lib/format-date.js'
import FileDialog from '../../docs/file-dialog.jsx'
import FileTypeIcon from '../../icons/file-type-icon.jsx'
import useDocActions from '../../../hooks/docs/use-doc-actions.js'
import useViewer from '../../../hooks/login/use-viewer.js'
import useSharedSamples from '../../../hooks/samples/use-shared-samples.js'
import DossierRowActions from './dossier-row-actions.jsx'
import { sampleFallback } from '../../../lib/dossier/explorer/dossier-tree-nest.js'

function rowClass(isFirst, indent, surfaceClass = 'bg-white') {
  return `flex items-center gap-3 ${surfaceClass} py-1.5 ${indent ? 'pr-3' : 'px-3'} ${isFirst ? '' : 'border-t border-badger-100'}`
}

function rowStyle(indent) {
  if (!indent) {
    return undefined
  }

  return { paddingLeft: indent }
}

function uploadedLabel(item, uploadedAt) {
  if (item.isFromAcademicAffairs) {
    return uploadedAt ? `Uploaded by Academic Affairs on ${uploadedAt}` : 'Uploaded by Academic Affairs'
  }

  return uploadedAt ? `Uploaded on ${uploadedAt}` : ''
}

function AnnualReviewRow({ item, isFirst, indent = 0, surfaceClass = 'bg-white' }) {
  const started = formatDate(item.createdAt, { empty: '' })

  return (
    <li className={rowClass(isFirst, indent, surfaceClass)} style={rowStyle(indent)}>
      <p className="min-w-0 flex-1 truncate text-sm text-badger-800">{item.name}</p>
      {started ? <p className="shrink-0 text-xs text-gray-500">{started}</p> : null}
    </li>
  )
}

function DossierDocRow({ item, isFirst, onDelete, badge = '', indent = 0, surfaceClass = 'bg-white' }) {
  const { openStoredDoc } = useDocActions()
  const viewer = useViewer()
  const uploadedAt = formatDate(item.createdAt, { empty: '' })
  const fileCreatedAt = formatDate(item.fileModifiedAt, { empty: '' })
  const uploaded = uploadedLabel(item, uploadedAt)
  const isReadOnlyForViewer = item.isFromAcademicAffairs && viewer.roleName !== 'admin'
  const canDelete = Boolean(onDelete) && !item.isLocked && !isReadOnlyForViewer

  return (
    <li className={rowClass(isFirst, indent, surfaceClass)} style={rowStyle(indent)}>
      <div className="flex min-w-0 flex-1 items-center gap-2">
        <FileTypeIcon docType={item.docType} name={item.name} />
        <div className="flex min-w-0 flex-col">
          <button
            type="button"
            onClick={() => openStoredDoc(item)}
            className="min-w-0 cursor-pointer truncate border-0 bg-transparent p-0 text-left text-sm text-badger-800 hover:underline"
          >
            {item.name}
          </button>
          {fileCreatedAt ? <p className="truncate text-xs text-gray-500">File created on {fileCreatedAt}</p> : null}
        </div>
        {badge ? <p className="shrink-0 text-xs font-medium text-badger-700">{badge}</p> : null}
      </div>
      <p className="flex shrink-0 items-center gap-3 text-xs whitespace-nowrap text-gray-500">
        {uploaded ? <span>{uploaded}</span> : null}
      </p>
      <DossierRowActions
        name={item.name}
        kind="file"
        label="File actions"
        canPreview
        canDelete={canDelete}
        onPreview={() => openStoredDoc(item)}
        onDelete={canDelete ? () => onDelete(item.id) : null}
      />
    </li>
  )
}

function DossierFileRow({ item, isFirst, onDelete, badge = '', indent = 0, surfaceClass = 'bg-white' }) {
  if (item.source === 'annual-review') {
    return <AnnualReviewRow item={item} isFirst={isFirst} indent={indent} surfaceClass={surfaceClass} />
  }

  return (
    <DossierDocRow
      item={item}
      isFirst={isFirst}
      onDelete={onDelete}
      badge={badge}
      indent={indent}
      surfaceClass={surfaceClass}
    />
  )
}

function sampleChoices(samples, sample) {
  return sampleFallback(samples, sample).filter(function hasId(item) {
    return Boolean(item?.id)
  })
}

function sampleTitle(name) {
  return String(name || '').replace(/^Sample - /, '')
}

function SampleChoice({ sample, onOpen }) {
  return (
    <li className="border-t border-badger-100 first:border-t-0">
      <button
        type="button"
        onClick={(event) => {
          event.preventDefault()
          event.stopPropagation()
          onOpen(sample.id)
        }}
        className="flex w-full cursor-pointer items-center justify-between gap-3 px-1 py-2 text-left hover:bg-badger-50"
      >
        <span className="min-w-0 truncate text-sm text-badger-800">{sampleTitle(sample.name)}</span>
        <span className="shrink-0 text-xs font-semibold text-badger-700">Open</span>
      </button>
    </li>
  )
}

function SampleDocButton({ sample, samples }) {
  const { openDossierSample } = useSharedSamples()
  const [isOpen, setIsOpen] = useState(false)
  const list = sampleChoices(samples, sample)

  function openSample(sampleId) {
    openDossierSample(sampleId)
  }

  if (!list.length) return null

  if (list.length === 1) {
    return (
      <button
        type="button"
        onClick={(event) => {
          event.preventDefault()
          event.stopPropagation()
          openSample(list[0].id)
        }}
        className="cursor-pointer rounded-lg border border-badger-200 bg-white px-2.5 py-1 text-[10px] font-semibold text-badger-700 hover:bg-badger-50"
      >
        View sample
      </button>
    )
  }

  return (
    <span
      onClick={(event) => {
        event.preventDefault()
        event.stopPropagation()
      }}
      onMouseDown={(event) => event.stopPropagation()}
    >
      <button
        type="button"
        onClick={(event) => {
          event.preventDefault()
          event.stopPropagation()
          setIsOpen(true)
        }}
        className="cursor-pointer rounded-lg border border-badger-200 bg-white px-2.5 py-1 text-[10px] font-semibold text-badger-700 hover:bg-badger-50"
      >
        View samples
      </button>
      {isOpen ? (
        <FileDialog
          title="Sample additional materials"
          description="Examples of documents that can go in Additional Materials."
          onClose={() => setIsOpen(false)}
        >
          <ul className="mt-3">
            {list.map(function renderSample(item) {
              return <SampleChoice key={item.id} sample={item} onOpen={openSample} />
            })}
          </ul>
        </FileDialog>
      ) : null}
    </span>
  )
}

export { DossierFileRow, SampleDocButton }
