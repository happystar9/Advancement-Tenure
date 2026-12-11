import { useState } from 'react'
import FolderIcon from '../../icons/folder-icon.jsx'
import ExpandChevron from '../../table/expand-chevron.jsx'
import DossierRowActions from './dossier-row-actions.jsx'
import DossierFolderAdd from './dossier-folder-add.jsx'
import { descriptionForLabel } from '../dossier-item-copy/index.js'
import { countCategoryItems } from '../../../lib/dossier/count-category-items.js'
import { DossierFileRow, SampleDocButton } from './dossier-file-row.jsx'
import RequiredMark from './required-mark.jsx'
import useDossierFolderDrop from '../../../hooks/dossier/use-dossier-folder-drop.js'
import useFolderUpload from '../../../hooks/dossier/use-folder-upload.js'
import { PresenceMark, StatusPill } from './dossier-tree-folder-status.jsx'
import { contentsLabel, countStatus, folderStatus } from '../../../lib/dossier/explorer/dossier-tree-folder-status.js'
import {
  dropLabel,
  FOLDER_ICON_CLASS,
  folderIndent,
  folderSamples,
  folderSummary,
  guideOffset,
  headingSummary,
  summaryPadding,
  summaryStateClass,
} from '../../../lib/dossier/explorer/dossier-tree-nest.js'
import { OBSERVATION_FILE_HIGHLIGHT } from '../../../lib/dossier/observation-prepare.js'
import { useDossierTree } from '../../../hooks/dossier/use-dossier-tree.js'
import DossierTreeProvider from './dossier-tree-context.jsx'
import ProgressBar from '../../progress-bar.jsx'

// The drop hint sits over the hidden summary so the row keeps its height while a file is dragged across it.
function FolderSummaryText({ summary, dropHint }) {
  return (
    <p className="mt-0.5 grid grid-cols-[minmax(0,1fr)] text-xs text-gray-500">
      <span className={`[grid-area:1/1] ${dropHint ? 'invisible' : ''}`}>{summary}</span>
      {dropHint ? <span className="truncate [grid-area:1/1]">{dropHint}</span> : null}
    </p>
  )
}

function FolderHeading({ title, summary, dropHint, isOpen, isNested, isRequired, showPresenceMark, fileCount }) {
  return (
    <div className="flex min-w-0 items-start gap-2">
      <span className="mt-[3px] flex">
        <ExpandChevron isOpen={isOpen} />
      </span>
      {showPresenceMark && !isNested ? <PresenceMark fileCount={fileCount} /> : null}
      <FolderIcon className={FOLDER_ICON_CLASS} />
      <div className="min-w-0">
        <p className={`flex min-w-0 items-baseline gap-0.5 text-sm text-badger-800 ${isNested ? 'font-normal' : 'font-medium'}`}>
          <span className="truncate">{title}</span>
          {isRequired ? <RequiredMark /> : null}
        </p>
        <FolderSummaryText summary={summary} dropHint={dropHint} />
      </div>
    </div>
  )
}

function FolderActions({ folder, folderId, categoryId, isNested, canAdd, status, extraAction, upload, isUploading, uploadError }) {
  const { actionLabel, isSingleFile, onDeleteFolder, showSample } = useDossierTree()

  return (
    <div className="flex items-center gap-2">
      {extraAction}
      {showSample ? <SampleDocButton samples={folderSamples(folder, isNested)} /> : null}
      {canAdd ? (
        <DossierFolderAdd
          categoryId={categoryId}
          folderId={folderId}
          onAdd={upload}
          isUploading={isUploading}
          uploadError={uploadError}
          actionLabel={actionLabel}
          isSingleFile={isSingleFile}
        />
      ) : null}
      {isNested ? (
        <DossierRowActions
          name={folder.name}
          kind="folder"
          label="Folder actions"
          canDelete={Boolean(onDeleteFolder)}
          onDelete={onDeleteFolder ? () => onDeleteFolder(folder.id) : null}
        />
      ) : null}
      {status ? <StatusPill tone={status.tone}>{status.label}</StatusPill> : null}
    </div>
  )
}

function TreeFolder({
  folder,
  categoryId,
  folderId = null,
  isNested = false,
  depth = 0,
  path = [],
  canAdd = false,
  onOpenChange,
  requirement = null,
  shouldWarnWhenEmpty = true,
  surfaceClass = 'bg-white',
  startsOpen = false,
  isHighlighted = false,
  displayName = '',
  showPresenceMark = false,
  statusMode = 'label',
  isCompact = false,
  emptyLabel = '',
  extraAction = null,
}) {
  const { onAdd, onDrop, audience, highlightFiles } = useDossierTree()
  const [isOpen, setIsOpen] = useState(startsOpen)
  const items = folder.items ?? []
  const nestedFolders = folder.folders ?? []
  const fileCount = countCategoryItems(folder)
  const hasContents = fileCount > 0 || nestedFolders.length > 0
  const fileCountLabel = contentsLabel(items, fileCount)
  const rowRequirement = isNested ? null : requirement
  const status = statusMode === 'count'
    ? countStatus(fileCount, rowRequirement, fileCountLabel)
    : folderStatus(fileCount, rowRequirement, shouldWarnWhenEmpty)
  const description = isNested ? '' : descriptionForLabel(folder.name, audience)
  const resolvedCategoryId = categoryId ?? folder.id
  const title = displayName || folder.name
  const folderPath = [...path, title]
  const isRequired = !isNested && requirement === 'required'
  const { isUploading, uploadCount, uploadError, upload } = useFolderUpload(onAdd)
  const { isDragOver, handleDragOver, handleDrop } = useDossierFolderDrop({
    onDrop: onDrop ? upload : null,
    categoryId: resolvedCategoryId,
    folderId,
  })

  function handleToggle(event) {
    event.stopPropagation()
    const nextOpen = event.currentTarget.open
    setIsOpen(nextOpen)
    onOpenChange?.(folder.id, nextOpen)
  }

  const filesAreHighlighted = isHighlighted || highlightFiles
  const summary = headingSummary({
    isUploading,
    uploadCount,
    fallback: folderSummary(description, fileCount, fileCountLabel, nestedFolders.length, emptyLabel),
  })

  return (
    <details
      className={`${depth ? '' : surfaceClass} ${isDragOver ? 'outline-2 -outline-offset-2 outline-orange-400' : ''}`}
      open={isOpen}
      onToggle={handleToggle}
      onDragOver={handleDragOver}
      onDrop={handleDrop}
    >
      <summary
        style={{ paddingLeft: `${folderIndent(depth)}px` }}
        className={`grid cursor-pointer grid-cols-[minmax(0,1fr)_auto] items-center gap-3 text-left [&::-webkit-details-marker]:hidden ${summaryStateClass(isHighlighted, isDragOver)} ${summaryPadding(depth, isCompact, isNested)}`}
      >
        <FolderHeading
          title={title}
          summary={summary}
          dropHint={isDragOver ? dropLabel(folderPath) : ''}
          isOpen={isOpen}
          isNested={isNested}
          isRequired={isRequired}
          showPresenceMark={showPresenceMark}
          fileCount={fileCount}
        />
        <FolderActions
          folder={folder}
          folderId={folderId}
          categoryId={resolvedCategoryId}
          isNested={isNested}
          canAdd={canAdd}
          status={status}
          extraAction={extraAction}
          upload={upload}
          isUploading={isUploading}
          uploadError={uploadError}
        />
        <ProgressBar isActive={isUploading} label="Uploading" className="col-span-2" />
      </summary>
      {hasContents ? (
        <DossierTreeContents
          items={items}
          nestedFolders={nestedFolders}
          depth={depth}
          path={folderPath}
          categoryId={resolvedCategoryId}
          canAdd={canAdd}
        />
      ) : (
        <div
          style={{ paddingLeft: `${folderIndent(depth + 1)}px` }}
          className={`border-t border-badger-100 py-2 pr-4 ${filesAreHighlighted ? OBSERVATION_FILE_HIGHLIGHT : ''}`}
        >
          <p className="text-xs text-gray-500">{emptyLabel || 'No files yet.'}</p>
        </div>
      )}
    </details>
  )
}

function DossierTreeContents({ items, nestedFolders, depth, path, categoryId, canAdd }) {
  const { onDeleteDoc, nestedStartsOpen, highlightFiles } = useDossierTree()
  const fileIndent = folderIndent(depth + 1)

  return (
    <div className="relative">
      <ul className="border-t border-badger-100">
        {nestedFolders.map((child, index) => (
          <li key={child.id} className={index === 0 ? '' : 'border-t border-badger-100'}>
            <TreeFolder
              folder={child}
              categoryId={categoryId}
              folderId={child.id}
              isNested
              depth={depth + 1}
              path={path}
              canAdd={canAdd}
              shouldWarnWhenEmpty={false}
              startsOpen={nestedStartsOpen}
            />
          </li>
        ))}
        {items.map((item, index) => (
          <DossierFileRow
            key={item.id}
            item={item}
            isFirst={nestedFolders.length === 0 && index === 0}
            onDelete={onDeleteDoc}
            indent={fileIndent}
            surfaceClass={highlightFiles ? OBSERVATION_FILE_HIGHLIGHT : 'bg-white'}
          />
        ))}
      </ul>
      <span
        aria-hidden="true"
        className="pointer-events-none absolute inset-y-0 w-px bg-badger-200"
        style={{ left: `${guideOffset(depth)}px` }}
      />
    </div>
  )
}

function DossierTreeFolder({
  onAdd,
  onDeleteDoc,
  onDeleteFolder,
  actionLabel,
  isSingleFile,
  onDrop,
  showSample,
  nestedStartsOpen,
  highlightFiles = false,
  audience,
  isHighlighted = false,
  ...folderProps
}) {
  return (
    <DossierTreeProvider
      onAdd={onAdd}
      onDeleteDoc={onDeleteDoc}
      onDeleteFolder={onDeleteFolder}
      actionLabel={actionLabel}
      isSingleFile={isSingleFile}
      onDrop={onDrop}
      showSample={showSample}
      nestedStartsOpen={nestedStartsOpen}
      highlightFiles={isHighlighted || highlightFiles}
      audience={audience}
    >
      <TreeFolder {...folderProps} isHighlighted={isHighlighted} />
    </DossierTreeProvider>
  )
}

export default DossierTreeFolder
