import { useState } from 'react'
import FileDialog from '../../docs/file-dialog.jsx'
import { copyRows } from '../../../lib/dossier/copy/copyable-categories.js'
import DossierCopyConfirm from './dossier-copy-confirm.jsx'
import DossierCopyTree from './dossier-copy-tree.jsx'
import {
  emptySelection,
  hasSelection,
  selectionPayload,
  toggleCategory,
  toggleDoc,
  toggleFolder,
} from '../../../lib/dossier/copy/copy-selection.js'
import { pastDossierSummary } from '../../../lib/dossier/copy/past-dossier-copy.js'
import useDossierCopy from '../../../hooks/dossier/use-dossier-copy.js'
import useDossierCopyPreview from '../../../hooks/dossier/use-dossier-copy-preview.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'
import ProgressBar from '../../progress-bar.jsx'

function blockedReason(copy) {
  if (copy.isCurrentLoading || copy.isListLoading) {
    return ''
  }

  if (copy.hasCurrentError || copy.hasListError) {
    return 'Could not load dossiers.'
  }

  if (copy.pastDossiers.length === 0) {
    return 'No past dossiers are available to copy from.'
  }

  if (!copy.canCopy) {
    return 'This dossier can no longer be edited, so files cannot be copied into it.'
  }

  return ''
}

function DossierCopyWizard({ facultyId, initialDossierId, title, onClose, onCopied }) {
  const copy = useDossierCopy(facultyId, initialDossierId)
  const [step, setStep] = useState('select')
  const [selection, setSelection] = useState(emptySelection)
  const [selectionSourceId, setSelectionSourceId] = useState(null)
  const selectionMatches = selectionSourceId === copy.sourceId
  const activeSelection = selectionMatches ? selection : emptySelection()
  const activeStep = selectionMatches ? step : 'select'
  const rows = copyRows(copy.sourceDossier?.categories, copy.sourceDossier?.copyCategories)
  const sourceReady = Boolean(
    copy.sourceDossier && Number(copy.sourceDossier.dossierId) === Number(copy.sourceId),
  )
  const payload = selectionPayload(rows, activeSelection)
  const reason = blockedReason(copy)
  const copyPreview = useDossierCopyPreview(facultyId, sourceReady && !reason ? copy.sourceId : null, payload)
  const plan = copyPreview.preview
  const canReview = !reason && sourceReady && hasSelection(payload) && Boolean(plan) && !plan.error && !copyPreview.isLoading
  const isLoading = copy.isCurrentLoading || copy.isListLoading || (copy.sourceId && !sourceReady && !copy.hasSourceError)

  function keepSelection(nextSelection) {
    setSelectionSourceId(copy.sourceId)
    setSelection(nextSelection)
  }

  async function confirmCopy() {
    const saved = await copy.copyItems(payload)

    if (!saved) {
      return
    }

    if (onCopied) {
      onCopied(saved)
    }

    onClose()
  }

  return (
    <FileDialog
      title={title}
      description="Choose a past dossier, then choose the folders and files to copy. Category names stay the same."
      onClose={onClose}
      panelClassName="max-w-2xl"
    >
      {reason ? <p className="mt-4 text-sm text-red-700">{reason}</p> : null}
      {copy.hasSourceError ? <p className="mt-4 text-sm text-red-700">Could not load that past dossier.</p> : null}
      {isLoading ? <p className="mt-4 text-sm text-gray-500">Loading...</p> : null}
      {!reason && !isLoading && copy.pastDossiers.length > 0 ? (
        <CopyBody
          copy={copy}
          rows={rows}
          selection={activeSelection}
          step={activeStep}
          plan={plan}
          onToggleCategory={(category) => keepSelection(toggleCategory(activeSelection, category))}
          onToggleFolder={(folder) => keepSelection(toggleFolder(activeSelection, folder))}
          onToggleDoc={(docId) => keepSelection(toggleDoc(activeSelection, docId))}
        />
      ) : null}
      {copy.errorMessage ? <p className="mt-3 text-sm text-red-700">{copy.errorMessage}</p> : null}
      {copyPreview.errorMessage ? <p className="mt-3 text-sm text-red-700">{copyPreview.errorMessage}</p> : null}
      {plan?.error ? <p className="mt-3 text-sm text-red-700">{plan.error}</p> : null}
      <CopyActions
        step={activeStep}
        canReview={canReview}
        canConfirm={canReview && !copy.isSaving}
        isSaving={copy.isSaving}
        onClose={onClose}
        onReview={() => {
          setSelectionSourceId(copy.sourceId)
          setStep('confirm')
        }}
        onBack={() => setStep('select')}
        onConfirm={confirmCopy}
      />
    </FileDialog>
  )
}

function CopyBody({ copy, rows, selection, step, plan, onToggleCategory, onToggleFolder, onToggleDoc }) {
  if (step === 'confirm' && plan && !plan.error) {
    return (
      <DossierCopyConfirm
        lines={plan.lines}
        replacesLetter={plan.replacesLetter}
      />
    )
  }

  return (
    <div className="mt-4">
      <label className="block text-sm font-medium text-badger-800">
        Past dossier
        <select
          value={copy.sourceId || ''}
          onChange={(event) => copy.chooseSource(event.target.value)}
          className="mt-1 w-full cursor-pointer rounded-xl border border-badger-200 bg-white px-3 py-2 text-sm text-badger-800"
        >
          {copy.pastDossiers.map(function renderOption(item) {
            const year = item.academicYear || 'Academic year unavailable'

            return (
              <option key={item.dossierId} value={item.dossierId}>
                {`${year} · ${pastDossierSummary(item)}`}
              </option>
            )
          })}
        </select>
      </label>
      <DossierCopyTree
        rows={rows}
        selection={selection}
        onToggleCategory={onToggleCategory}
        onToggleFolder={onToggleFolder}
        onToggleDoc={onToggleDoc}
      />
    </div>
  )
}

function CopyActions(props) {
  return (
    <>
      <CopyButtons {...props} />
      <ProgressBar isActive={props.isSaving} label="Copying" className="mt-3" />
    </>
  )
}

function CopyButtons({ step, canReview, canConfirm, isSaving, onClose, onReview, onBack, onConfirm }) {
  return (
    <div className="mt-4 flex justify-end gap-2">
      {step === 'confirm' ? (
        <button
          type="button"
          onClick={onConfirm}
          disabled={!canConfirm}
          className={PRIMARY_BUTTON}
        >
          {isSaving ? 'Copying...' : 'Copy to current dossier'}
        </button>
      ) : (
        <button
          type="button"
          onClick={onReview}
          disabled={!canReview}
          className={PRIMARY_BUTTON}
        >
          Review copy
        </button>
      )}
      <button
        type="button"
        onClick={step === 'confirm' ? onBack : onClose}
        disabled={isSaving}
        className={SECONDARY_BUTTON}
      >
        {step === 'confirm' ? 'Back' : 'Cancel'}
      </button>
    </div>
  )
}

export default DossierCopyWizard
