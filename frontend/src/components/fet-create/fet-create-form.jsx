import { useState } from 'react'
import useFetCreateForm from '../../hooks/fet-create/use-fet-create-form.js'
import { formatDateTime } from '../../lib/format-date.js'
import { displayReviewType, reviewLabel, targetRankFor } from '../../lib/dossier/review-label.js'
import LandingBackButton from '../landing/landing-back-button.jsx'
import FetAssignConfirmDialog from './fet-assign-confirm-dialog.jsx'
import { ACCENT_BUTTON, SECONDARY_BUTTON } from '../button-styles.js'
import FetCandidateHeader from './fet-candidate-header.jsx'
import FetCompositionList from './fet-composition-list.jsx'
import FetDeleteButton from './fet-delete-button.jsx'
import FetTeamSeats from './fet-team-seats.jsx'
import { listTeamChanges } from '../../lib/fet-create/fet-team-changes.js'

function buildSummary(form) {
  const candidate = form.candidate
  const targetRank = candidate?.targetRank || targetRankFor(candidate?.rank)
  const lead = form.members.find((member) => String(member.id) === String(form.seats.leadId))

  return {
    facultyName: candidate?.name ?? '',
    reviewLabel: form.isTrackChoice ? reviewLabel(form.reviewType, targetRank) : displayReviewType(candidate),
    dueDate: form.dueDate,
    leadName: lead?.name ?? '',
    memberNames: form.members.filter((member) => member !== lead).map((member) => member.name),
  }
}

function TeamTimestamps({ team }) {
  return (
    <p className="text-xs text-gray-500">
      Created {formatDateTime(team.createdAt)}
      {team.updatedAt ? ` · Updated ${formatDateTime(team.updatedAt)}` : ''}
    </p>
  )
}

function FetCreateForm({
  facultyOptions,
  pool,
  existingTeam,
  preselectedFacultyId,
  preselectedReviewType,
  isReviewTypeEditable = false,
  onBack,
  onSave,
  onDelete,
  isSaving,
  saveError,
}) {
  const form = useFetCreateForm({
    facultyOptions,
    pool,
    existingTeam,
    preselectedFacultyId,
    preselectedReviewType,
    isReviewTypeEditable,
  })
  const [isConfirming, setIsConfirming] = useState(false)

  function openConfirm() {
    if (form.canSubmit) {
      setIsConfirming(true)
    }
  }

  function confirmSave() {
    setIsConfirming(false)
    onSave(form.buildPayload())
  }

  const changes = form.isEditing && isConfirming
    ? listTeamChanges({
      existingTeam,
      pool,
      draft: { reviewType: form.reviewType, dueDate: form.dueDate, leadId: form.seats.leadId, memberIds: form.memberIds },
    })
    : []

  return (
    <div className="mx-auto w-full max-w-2xl">
      <div className="mb-4">
        <LandingBackButton label="Back" onClick={onBack} />
      </div>

      <section className="grid gap-6 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-badger-100">
        <div className="grid gap-1">
          <h1 className="text-2xl font-semibold text-badger-800">
            {form.isEditing ? 'Edit Faculty Evaluation Team' : 'New Faculty Evaluation Team'}
          </h1>
          {form.isEditing ? <TeamTimestamps team={existingTeam} /> : null}
        </div>

        <FetCandidateHeader form={form} facultyOptions={facultyOptions} />

        <FetTeamSeats
          pool={pool}
          candidate={form.candidate}
          seats={form.seats}
          rosterIds={(existingTeam?.roster ?? []).map((member) => String(member.id))}
          onSeatChange={form.setSeat}
          onExtraChange={form.setExtra}
          onAddExtra={form.addExtra}
          onRemoveExtra={form.removeExtra}
        />

        <div className="grid gap-4 border-t border-badger-100 pt-4">
          <FetCompositionList rules={form.requirements} />

          {saveError ? <p role="alert" className="text-sm text-red-700">{saveError}</p> : null}

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              disabled={!form.canSubmit || isSaving}
              onClick={openConfirm}
              className={ACCENT_BUTTON}
            >
              {form.isEditing ? 'Save team' : 'Assign team'}
            </button>
            <button type="button" onClick={onBack} className={SECONDARY_BUTTON}>
              Cancel
            </button>
          </div>

          {form.isEditing && onDelete ? <FetDeleteButton isSaving={isSaving} onDelete={onDelete} /> : null}
        </div>
      </section>

      {isConfirming ? (
        <FetAssignConfirmDialog
          isEditing={form.isEditing}
          summary={buildSummary(form)}
          changes={changes}
          isSaving={isSaving}
          onCancel={() => setIsConfirming(false)}
          onConfirm={confirmSave}
        />
      ) : null}
    </div>
  )
}

export default FetCreateForm
