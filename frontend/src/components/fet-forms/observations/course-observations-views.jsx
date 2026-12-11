import CourseObservationsHeader from './course-observations-header.jsx'
import FetDetailCard from '../fet-detail-card.jsx'
import ObservationList from './observation-list.jsx'
import FORM_C_COMPONENTS from '../form-c/form-c-components.js'
import { observerName } from '../../../lib/fet-forms/shared/form-review-helpers.js'

function ObservationStatusLists({ yours, team, roster, dueDate, isDueOverdue, onView, onViewFile }) {
  return (
    <>
      <ObservationList
        title="Your observations"
        emptyMessage="You have no observations yet."
        observations={yours}
        roster={roster}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        onView={onView}
        onViewFile={onViewFile}
      />
      <ObservationList
        title="Other team member observations"
        emptyMessage="No other observations submitted yet."
        observations={team}
        roster={roster}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        onView={onView}
        onViewFile={onViewFile}
      />
    </>
  )
}

function ObservationListCard({ workspace, facultyName, dueDate, isDueOverdue, canWrite, roster, onViewFile, onOpenSample }) {
  const { editor } = workspace

  return (
    <FetDetailCard>
      <div className="p-4 sm:p-6">
        <div className="mb-5">
          <CourseObservationsHeader
            facultyName={facultyName}
            dueDate={dueDate}
            isDueOverdue={isDueOverdue}
            showTitle={false}
            isOnline={workspace.isOnline}
            isCompleted={editor.active?.status === 'submitted'}
            canWrite={canWrite}
            isWorking={workspace.isWorking}
            onStartOnline={() => editor.start('c1')}
            onUpload={() => workspace.startUpload()}
            onOpenSample={onOpenSample}
          />
          {workspace.transitionError ? (
            <p role="alert" className="mt-3 text-sm text-red-700">{workspace.transitionError}</p>
          ) : null}
        </div>
        <ObservationStatusLists
          yours={workspace.yours}
          team={workspace.team}
          roster={roster}
          dueDate={dueDate}
          isDueOverdue={isDueOverdue}
          onView={editor.viewObservation}
          onViewFile={onViewFile}
        />
      </div>
    </FetDetailCard>
  )
}

function ObservationOnlineForm({
  workspace, facultyName, reviewerName, canWrite, roster, dueDate, isDueOverdue, onViewFile, courseOptions,
}) {
  const { editor } = workspace
  const FormC = FORM_C_COMPONENTS[editor.entryMode]
  const isEditable = canWrite && !editor.isReadOnly

  return (
    <FormC
      key={editor.formKey}
      facultyName={facultyName}
      reviewerName={editor.active ? observerName(editor.active, roster) : reviewerName}
      payload={editor.active?.payload}
      isReadOnly={editor.isReadOnly}
      isSaving={workspace.isWorking}
      error={editor.actionError}
      dueDate={dueDate}
      isDueOverdue={isDueOverdue}
      isDueDone={editor.active?.status === 'submitted'}
      hideBack
      onCancel={workspace.hasSubmittedObservation ? workspace.cancel : undefined}
      onAutosave={isEditable ? editor.autosave : undefined}
      onSubmit={workspace.submitOnline}
      evidence={editor.active?.evidence ?? []}
      onAddEvidence={isEditable ? editor.addEvidence : undefined}
      onRemoveEvidence={isEditable ? editor.removeEvidence : undefined}
      onViewEvidence={onViewFile}
      onRegisterFlush={workspace.registerFlush}
      onModalityChange={editor.isReadOnly ? undefined : workspace.changeModality}
      courseOptions={courseOptions}
    />
  )
}

export { ObservationListCard, ObservationOnlineForm }
