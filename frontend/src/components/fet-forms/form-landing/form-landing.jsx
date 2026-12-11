import DueStamp from "../due-stamp.jsx";
import FetDetailCard from "../fet-detail-card.jsx";
import FormDAcknowledgments from "../acknowledgments/form-d-acknowledgments.jsx";
import AdditionalReviews from "../comprehensive/additional-reviews.jsx";
import FormLandingHeader from "./form-landing-header.jsx";
import ObservationList from "../observations/observation-list.jsx";
import FormRecordRow from "./form-record-row.jsx";
import { openRecord } from "../../../lib/fet-forms/open-record.js";

function reviewSourceLabel(record) {
  if (record?.source === "file") {
    return "Uploaded PDF";
  }

  return "Online form";
}

function ComprehensiveReviewCard({
  record,
  dueDate,
  isDueOverdue = false,
  canWrite,
  acknowledgments = [],
  viewer,
  onSaveAcknowledgment,
  onViewReview,
  onViewFile,
  isPacketClosed = false,
}) {
  const isDraft = record.status !== "submitted";
  const isOnlineDraft = record.source === "form" && isDraft;
  const actionLabel = isOnlineDraft && canWrite ? "Edit" : "View";

  return (
    <div className="mt-4">
      <p className="text-sm font-medium text-badger-800">Comprehensive review on file</p>
      <div className="mt-2 rounded-xl border border-badger-100 bg-white px-4 py-3">
        <FormRecordRow
          className="flex items-center justify-between gap-4 text-sm"
          title="Comprehensive Review (Form D)"
          meta={reviewSourceLabel(record)}
          details={isDraft ? <DueStamp value={dueDate} isOverdue={isDueOverdue} className="mt-1" /> : null}
          record={record}
          actionLabel={actionLabel}
          onAction={() => openRecord(record, onViewReview, onViewFile)}
        />
        <FormDAcknowledgments
          acknowledgments={acknowledgments}
          allMembersAcknowledged={record.allMembersAcknowledged}
          isSubmitted={!isDraft}
          viewer={viewer}
          onSave={onSaveAcknowledgment}
          isPacketClosed={isPacketClosed}
        />
      </div>
    </div>
  );
}

function FormLanding({
  kind,
  facultyName,
  canWrite,
  canSubmit = false,
  canWriteAdditional = false,
  observations = [],
  roster = [],
  record,
  additionalReviews = [],
  acknowledgments = [],
  allMembersAcknowledged = false,
  isPacketClosed = false,
  isLoading = false,
  error = "",
  notice = "",
  dueDate,
  isDueOverdue = false,
  description = "",
  emptyCopy,
  viewer,
  onSaveAcknowledgment,
  onSubmitReview,
  onModeChange,
  onViewObservation,
  onViewFile,
  onViewReview,
  onStartAdditionalOnline,
  onStartAdditionalUpload,
  onViewAdditional,
  onDeleteAdditional,
}) {
  const isObservation = kind === "observation";
  const isSubmitted = record?.status === "submitted";
  const canStart = canWrite && !isSubmitted && !isLoading;
  const canSubmitDraft =
    Boolean(canSubmit && record && !isSubmitted && !isLoading && onSubmitReview);
  const showFetProcess = !isObservation && Boolean(onSaveAcknowledgment || canWriteAdditional);
  const ackRows = acknowledgments.length ? acknowledgments : record?.acknowledgments || [];
  const processAcknowledged =
    allMembersAcknowledged || Boolean(record?.allMembersAcknowledged);

  return (
    <FetDetailCard>
      <div className="px-4 py-4">
      <FormLandingHeader
        isObservation={isObservation}
        facultyName={facultyName}
        description={description}
        showFetProcess={showFetProcess}
        isSubmitted={isSubmitted}
        allMembersAcknowledged={processAcknowledged}
        record={record}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        emptyCopy={emptyCopy}
        canStart={canStart}
        canSubmitDraft={canSubmitDraft}
        onModeChange={onModeChange}
        onSubmitReview={onSubmitReview}
      />
      {notice ? (
        <p
          role="status"
          className="mt-3 rounded-lg bg-green-50 px-4 py-3 text-sm text-green-800">
          {notice}
        </p>
      ) : null}
      {error ? (
        <p role="status" className="mt-3 text-sm text-red-700">
          {error}
        </p>
      ) : null}
      {isLoading ? (
        <p className="mt-3 text-sm text-gray-500">Loading...</p>
      ) : null}
      {isObservation ? (
        <ObservationList
          observations={observations}
          roster={roster}
          dueDate={dueDate}
          isDueOverdue={isDueOverdue}
          onView={onViewObservation}
          onViewFile={onViewFile} />
      ) : null}
      {!isObservation && record ? (
        <ComprehensiveReviewCard
          record={record}
          dueDate={dueDate}
          isDueOverdue={isDueOverdue}
          canWrite={canWrite}
          acknowledgments={ackRows}
          viewer={viewer}
          onSaveAcknowledgment={onSaveAcknowledgment}
          onViewReview={onViewReview}
          onViewFile={onViewFile}
          isPacketClosed={isPacketClosed}
        />
      ) : null}
      {!isObservation && !record && showFetProcess ? (
        <FormDAcknowledgments
          acknowledgments={ackRows}
          roster={roster}
          allMembersAcknowledged={allMembersAcknowledged}
          isSubmitted={false}
          viewer={viewer}
          isPacketClosed={isPacketClosed}
        />
      ) : null}
      {!isObservation && (canWriteAdditional || additionalReviews.length > 0) ? (
        <AdditionalReviews
          reviews={additionalReviews}
          viewer={viewer}
          canWrite={canWriteAdditional}
          isPacketClosed={isPacketClosed}
          onStartOnline={onStartAdditionalOnline}
          onStartUpload={onStartAdditionalUpload}
          onView={onViewAdditional}
          onViewFile={onViewFile}
          onDelete={onDeleteAdditional}
        />
      ) : null}
      </div>
    </FetDetailCard>
  );
}

export default FormLanding
