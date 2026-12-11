import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import DossierTreeFolder from './dossier-tree-folder.jsx'
import {
  canUploadCategory,
  explorerProgress,
  readOnlyExplorerRows,
  uploadExplorerRows,
} from '../../../lib/dossier/explorer/dossier-explorer-folders.js'
import DossierProgressCard from '../walk/dossier-progress-card.jsx'
import StudentEvaluationsButton from '../student-evaluations-button.jsx'
import CoursesTaughtDialog from '../courses-taught-dialog.jsx'
import DossierCopyWizard from '../copy/dossier-copy-wizard.jsx'
import DossierCycleChoice from '../walk/dossier-cycle-choice.jsx'
import RequiredMark from './required-mark.jsx'
import useViewer from '../../../hooks/login/use-viewer.js'
import {
  observationRowExpand,
  OBSERVATION_CATEGORY_HIGHLIGHT,
} from '../../../lib/dossier/observation-prepare.js'
import ExplorerEditHeader from './dossier-explorer-header.jsx'
import { copyLandingParams } from '../../../lib/landing/landing-params.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

function openDossierHelp(navigate, searchParams) {
  const next = new URLSearchParams()

  next.set('view', 'learn')
  next.set('topic', 'dossier')
  next.set('from', 'dossier')
  copyLandingParams(next, searchParams)

  navigate(`/home?${next.toString()}`)
}

function DossierExplorerRow({ row, options, expand = null }) {
  const { canAdd, actionLabel, onAdd, onDeleteDoc, onDeleteFolder, isReadOnly, audience = 'faculty' } = options
  const isReadonly = row.requirement === 'readonly'
  const isFull = Boolean(row.isSingleFile) && row.fileCount > 0
  const canEditRow = canAdd && !isReadonly && canUploadCategory(row.category)
  const canAddRow = canEditRow && !isFull
  const requirement = isReadonly ? null : row.requirement
  const isHighlighted = Boolean(expand?.isHighlighted)

  return (
    <DossierTreeFolder
      folder={row.category}
      categoryId={row.category.id}
      displayName={row.displayName}
      requirement={requirement}
      showPresenceMark
      statusMode="count"
      actionLabel={actionLabel}
      isSingleFile={Boolean(row.isSingleFile)}
      canAdd={canAddRow}
      onAdd={canAddRow ? onAdd : null}
      onDrop={canAddRow ? onAdd : null}
      onDeleteDoc={canEditRow ? onDeleteDoc : null}
      onDeleteFolder={canEditRow ? onDeleteFolder : null}
      shouldWarnWhenEmpty={false}
      emptyLabel={row.emptyLabel || ''}
      surfaceClass={isHighlighted ? OBSERVATION_CATEGORY_HIGHLIGHT : 'bg-white'}
      isCompact
      showSample={!isReadOnly}
      isHighlighted={isHighlighted}
      startsOpen={Boolean(expand?.startsOpen)}
      nestedStartsOpen={Boolean(expand?.nestedStartsOpen)}
      audience={audience}
      extraAction={row.hasEvaluationsLink ? <StudentEvaluationsButton /> : null}
    />
  )
}

function RequiredHint() {
  return (
    <p className="flex items-center gap-1.5 text-xs text-gray-600">
      <RequiredMark />
      required
    </p>
  )
}

const SECTION_WITH_ASIDE = 'grid items-start gap-x-4 lg:grid-cols-[minmax(0,1fr)_17rem]'

// The aside starts level with the list, not the section heading.
function DossierSection({ title, badge = null, note, action = null, aside = null, children, className = 'mt-6' }) {
  const hasHeader = Boolean(title || note || action)

  return (
    <section className={aside ? `${className} ${SECTION_WITH_ASIDE}` : className}>
      {hasHeader ? (
        <div className="flex flex-wrap items-center gap-3 px-1 lg:col-start-1">
          {title ? <h2 className="text-sm font-semibold uppercase tracking-wide text-badger-800">{title}</h2> : null}
          {title ? badge : null}
          {note ? <p className="text-xs text-gray-600">{note}</p> : null}
          {action}
        </div>
      ) : null}
      <ul className="mt-2 overflow-hidden rounded-2xl border border-badger-100 bg-white lg:col-start-1">{children}</ul>
      {aside ? (
        <div className={`mt-4 lg:col-start-2 lg:mt-2 ${hasHeader ? 'lg:row-start-2' : 'lg:row-start-1'}`}>{aside}</div>
      ) : null}
    </section>
  )
}

function folderRowClass(index, isHighlighted) {
  return `${index === 0 ? '' : 'border-t border-badger-100'} ${isHighlighted ? OBSERVATION_CATEGORY_HIGHLIGHT : ''}`
}

function ExplorerPrepareBar({ expandMode, onExpandAll, onCollapseAll }) {
  return (
    <button
      type="button"
      onClick={expandMode === 'all' ? onCollapseAll : onExpandAll}
      className={`${SECONDARY_BUTTON} ml-auto`}
    >
      {expandMode === 'all' ? 'Collapse all' : 'Expand all'}
    </button>
  )
}

function ExplorerFolderItems({ rows, options, expandFor }) {
  return rows.map(function renderRow(row, index) {
    const expand = expandFor(row)

    return (
      <li key={`${row.label}-${expand.expandTick}`} className={folderRowClass(index, expand.isHighlighted)}>
        <DossierExplorerRow row={row} options={options} expand={expand} />
      </li>
    )
  })
}

function ExplorerIntro({ isReadOnly, editHeader, heading, headingId, header, headerNote, expandToggle }) {
  return (
    <>
      {isReadOnly ? null : editHeader}
      {isReadOnly ? null : (
        <p className="mt-1 px-1 text-sm text-gray-600">
          Keep this dossier current throughout the year. Add evidence as your work happens, then share it when a review begins.
        </p>
      )}
      {heading ? (
        <h2 id={headingId || undefined} className={`text-lg font-semibold text-badger-800 ${isReadOnly ? '' : 'mt-4'}`}>
          {heading}
        </h2>
      ) : null}
      {header ? (
        <div className="flex flex-wrap items-end justify-between gap-3">
          {header}
          <div className="ml-auto flex flex-col items-end justify-between gap-2 self-stretch">
            {headerNote}
            {expandToggle}
          </div>
        </div>
      ) : null}
    </>
  )
}

function DossierExplorer({
  categories,
  isSubmitted,
  needsAaReview = false,
  aaStatus = null,
  editDue = '',
  isEditOverdue = false,
  canAdd,
  onAdd,
  onDeleteDoc,
  onDeleteFolder,
  onShare,
  onCopied,
  isReadOnly = false,
  showProgress = !isReadOnly,
  uploadsTitle = 'Your uploads',
  hasFetTeam = false,
  isFetReviewDue = false,
  hasPastDossiers = false,
  reviews = [],
  includeHeld = false,
  needsCycleChoice = false,
  hasPastDossier = false,
  cycleError = '',
  isChoosingCycle = false,
  onChooseCycle,
  highlightedLabels = [],
  heading = '',
  headingId = '',
  header = null,
  headerNote = null,
  audience = 'faculty',
  coursesFacultyId = null,
}) {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const viewer = useViewer()
  const [isCopyOpen, setIsCopyOpen] = useState(false)
  const [isCoursesOpen, setIsCoursesOpen] = useState(false)
  const [expandMode, setExpandMode] = useState(highlightedLabels.length ? 'highlighted' : 'closed')
  const [expandTick, setExpandTick] = useState(0)
  const facultyId = viewer.facultyId
  const uploadRows = uploadExplorerRows(categories, reviews, includeHeld)
  const readOnlyRows = readOnlyExplorerRows(categories, reviews, includeHeld)
  const actionLabel = isSubmitted ? 'Update' : 'Upload'
  const showCopy = (hasPastDossier || hasPastDossiers) && !needsCycleChoice
  const showShareButton = isFetReviewDue || isSubmitted
  const isShareDisabled = isSubmitted

  function expandAll() {
    setExpandMode('all')
    setExpandTick((tick) => tick + 1)
  }

  function collapseAll() {
    setExpandMode('closed')
    setExpandTick((tick) => tick + 1)
  }

  const expandToggle = <ExplorerPrepareBar expandMode={expandMode} onExpandAll={expandAll} onCollapseAll={collapseAll} />

  function rowExpand(row) {
    return observationRowExpand(row.label, highlightedLabels, expandMode, expandTick)
  }

  const rowOptions = { canAdd, actionLabel, onAdd, onDeleteDoc, onDeleteFolder, isReadOnly, audience }
  const readOnlyOptions = { ...rowOptions, canAdd: false, onDeleteDoc: null, onDeleteFolder: null }
  const editHeader = (
    <ExplorerEditHeader
      isReadOnly={isReadOnly}
      isSubmitted={isSubmitted}
      needsAaReview={needsAaReview}
      aaStatus={aaStatus}
      hasFetTeam={hasFetTeam}
      editDue={editDue}
      isEditOverdue={isEditOverdue}
      showCopy={showCopy}
      showShareButton={showShareButton}
      isShareDisabled={isShareDisabled}
      onShare={onShare}
      onCopy={() => setIsCopyOpen(true)}
      onCourses={coursesFacultyId ? () => setIsCoursesOpen(true) : null}
      onHelp={() => openDossierHelp(navigate, searchParams)}
    />
  )

  return (
    <div>
      <ExplorerIntro
        isReadOnly={isReadOnly}
        editHeader={editHeader}
        heading={heading}
        headingId={headingId}
        header={header}
        headerNote={headerNote}
        expandToggle={expandToggle}
      />
      <DossierSection
        title={header ? '' : uploadsTitle}
        badge={isReadOnly ? null : <RequiredHint />}
        note={canAdd ? `Drag and drop or click ${actionLabel}` : ''}
        action={header ? null : expandToggle}
        aside={showProgress ? (
          <DossierProgressCard progress={explorerProgress(categories, reviews, includeHeld)} isOwnDossier={!isReadOnly} />
        ) : null}
        className="mt-4"
      >
        <ExplorerFolderItems rows={uploadRows} options={rowOptions} expandFor={rowExpand} />
      </DossierSection>
      <DossierSection title="Read only">
        <ExplorerFolderItems rows={readOnlyRows} options={readOnlyOptions} expandFor={rowExpand} />
      </DossierSection>
      {needsCycleChoice && !isReadOnly ? (
        <DossierCycleChoice
          errorMessage={cycleError}
          isSaving={isChoosingCycle}
          onChoose={onChooseCycle}
        />
      ) : null}
      {isCopyOpen ? (
        <DossierCopyWizard
          facultyId={facultyId}
          title="Copy from a past dossier"
          onClose={() => setIsCopyOpen(false)}
          onCopied={onCopied}
        />
      ) : null}
      {isCoursesOpen ? (
        <CoursesTaughtDialog facultyId={coursesFacultyId} onClose={() => setIsCoursesOpen(false)} />
      ) : null}
    </div>
  )
}

export default DossierExplorer
