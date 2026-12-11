import ObservationPanel from "../observations/observation-panel.jsx";
import ComprehensivePanel from "../comprehensive/comprehensive-panel.jsx";
import TaskPlaceholder from "./task-placeholder.jsx";
import { displayReviewType } from "../../../lib/dossier/review-label.js";
import isTeamPacketClosed from "../../../lib/fet-forms/shared/packet-closed.js";

export function renderTask({
  activeForm,
  facultyName,
  reviewerName,
  viewerFacultyId,
  roleName,
  reviewType,
  team,
  observations,
  comprehensive,
  previewDoc,
  dueDate,
  isDueOverdue = false,
  description = "",
  onObservationOpenChange,
  observationBackLabel,
}) {
  if (activeForm === "observation") {
    const canWrite = Boolean(observations?.canWrite);

    return (
      <ObservationPanel
        facultyName={facultyName}
        reviewerName={reviewerName}
        viewerFacultyId={viewerFacultyId}
        canWrite={canWrite}
        roster={team?.roster ?? []}
        observations={observations?.observations ?? []}
        isLoading={observations?.isLoading ?? false}
        onCreateDraft={observations?.createDraft}
        onSave={observations?.saveDraft}
        onSubmit={observations?.submit}
        onSubmitFile={observations?.submitFile}
        onDiscard={observations?.discardDraft}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        onViewFile={previewDoc}
        onFormOpenChange={onObservationOpenChange}
        backLabel={observationBackLabel}
        description={description}
      />
    );
  }

  if (activeForm === "comprehensive") {
    const canWrite = Boolean(comprehensive?.canWrite);
    const isFet = Boolean(comprehensive?.isFet);

    return (
      <ComprehensivePanel
        key={team?.reviewId || facultyName}
        facultyName={facultyName}
        department={team?.department}
        division={team?.division}
        reviewerName={reviewerName}
        undergoing={displayReviewType(team) || reviewType}
        isFet={isFet}
        canWrite={canWrite}
        canSubmit={Boolean(comprehensive?.canSubmit)}
        canWriteAdditional={Boolean(comprehensive?.canWriteAdditional)}
        record={comprehensive?.record}
        additionalReviews={comprehensive?.additionalReviews ?? []}
        acknowledgments={comprehensive?.acknowledgments ?? []}
        allMembersAcknowledged={Boolean(comprehensive?.allMembersAcknowledged)}
        isPacketClosed={isTeamPacketClosed(team)}
        isLetterSent={Boolean(comprehensive?.isLetterSent)}
        roster={team?.roster ?? []}
        isLoading={comprehensive?.isLoading ?? false}
        hasError={comprehensive?.hasError ?? false}
        emptyCopy={
          canWrite
            ? undefined
            : "No comprehensive review is on file."
        }
        viewer={{ facultyId: viewerFacultyId, roleName }}
        onSave={comprehensive?.saveDraft}
        onSubmit={comprehensive?.submit}
        onReopen={isFet ? comprehensive?.reopen : undefined}
        onUploadFile={comprehensive?.uploadFile}
        onSaveAcknowledgment={isFet ? comprehensive?.saveAcknowledgment : undefined}
        onSaveAdditional={comprehensive?.saveAdditionalDraft}
        onSubmitAdditional={comprehensive?.submitAdditional}
        onSubmitAdditionalFile={comprehensive?.submitAdditionalFile}
        onUploadAdditionalFile={comprehensive?.uploadAdditionalFile}
        onDeleteAdditional={comprehensive?.removeAdditional}
        onDeleteFile={comprehensive?.removeFile}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        onViewFile={previewDoc}
      />
    );
  }

  return (
    <TaskPlaceholder
      title="Faculty Review"
      description="Select a step from the review workflow."
    />
  );
}
