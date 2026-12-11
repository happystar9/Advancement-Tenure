import { useEffect } from "react";
import ObservationUploadModal from "./observation-upload-modal.jsx";
import FormLanding from "../form-landing/form-landing.jsx";
import FORM_C_COMPONENTS from "../form-c/form-c-components.js";
import { isFormCMode } from "../../../lib/fet-forms/forms/form-c-payload.js";
import useObservationEditor from "../../../hooks/fet-forms/observation/use-observation-editor.js";
import useToast from "../../../hooks/use-toast.js";
import { SECONDARY_BUTTON } from "../../button-styles.js";

function ObservationPanel({
  facultyName,
  reviewerName,
  viewerFacultyId,
  canWrite,
  roster = [],
  observations = [],
  dueDate,
  isDueOverdue = false,
  isLoading = false,
  onCreateDraft,
  onSave,
  onSubmit,
  onSubmitFile,
  onDiscard,
  onViewFile,
  onFormOpenChange,
  backLabel = "",
  description = "",
}) {
  const showToast = useToast();
  const editor = useObservationEditor({
    viewerFacultyId,
    canWrite,
    onCreateDraft,
    onSave,
    onSubmit,
    onSubmitFile,
    onDiscard,
  });
  const isFormOpen = isFormCMode(editor.entryMode);

  useEffect(() => {
    onFormOpenChange?.(isFormOpen);
  }, [isFormOpen, onFormOpenChange]);

  async function submit(payload) {
    await editor.submit(payload);
    showToast?.("Observation submitted.");
  }

  async function submitFile(file, formType) {
    await editor.submitFile(file, formType);
    showToast?.("Observation submitted.");
  }

  // A backLabel swaps the small title-bar Back for a full button above the form, like Form D.
  function renderStandaloneBack({ flush }) {
    async function goBack() {
      await flush();
      editor.backToList();
    }

    return (
      <div className="mb-4 flex items-center">
        <button type="button" onClick={goBack} disabled={editor.isWorking} className={`${SECONDARY_BUTTON} w-fit`}>
          {backLabel}
        </button>
      </div>
    );
  }

  if (isFormOpen) {
    const FormC = FORM_C_COMPONENTS[editor.entryMode];

    return (
      <div>
        <FormC
          key={editor.formKey}
          facultyName={facultyName}
          reviewerName={reviewerName}
          payload={editor.active?.payload}
          isReadOnly={editor.isReadOnly}
          isSaving={editor.isWorking}
          error={editor.actionError}
          onBack={editor.backToList}
          hideBack={Boolean(backLabel)}
          renderToolbar={backLabel ? renderStandaloneBack : undefined}
          onCancel={editor.cancel}
          onAutosave={canWrite && !editor.isReadOnly ? editor.autosave : undefined}
          onSubmit={submit} />
      </div>
    );
  }

  return (
    <>
      <FormLanding
        kind="observation"
        facultyName={facultyName}
        canWrite={canWrite}
        observations={observations}
        roster={roster}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        description={description}
        isLoading={isLoading || (editor.isWorking && editor.entryMode !== "upload")}
        error={editor.actionError}
        onModeChange={editor.start}
        onViewObservation={editor.viewObservation}
        onViewFile={onViewFile} />
      {editor.entryMode === "upload" ? (
        <ObservationUploadModal
          onClose={editor.closeUpload}
          onSubmit={submitFile} />
      ) : null}
    </>
  );
}

export default ObservationPanel
