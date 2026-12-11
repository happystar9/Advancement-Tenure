import { useEffect, useRef, useState } from "react";
import createFormAutosave from "../../../lib/fet-forms/forms/create-form-autosave.js";
import createAutosaveNotice from "../../../lib/fet-forms/forms/create-autosave-notice.js";

function useFormAutosave(form, onAutosave, isEnabled, onSaved) {
  const saveRef = useRef(onAutosave);
  const onSavedRef = useRef(onSaved);
  const noticeRef = useRef(null);
  const controllerRef = useRef(null);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    saveRef.current = onAutosave;
    onSavedRef.current = onSaved;
  }, [onAutosave, onSaved]);

  useEffect(() => {
    if (!isEnabled || !saveRef.current) {
      return undefined;
    }

    let isMounted = true;
    const notice = onSavedRef.current
      ? createAutosaveNotice(() => onSavedRef.current?.())
      : null;
    noticeRef.current = notice;

    controllerRef.current = createFormAutosave(async function save(currentForm) {
      notice?.cancel();
      setError("");
      setStatus("Saving...");

      try {
        await saveRef.current(currentForm);

        if (isMounted) {
          setStatus("Draft saved.");
          notice?.saved(currentForm);
        }
      } catch (error) {
        if (isMounted) {
          const message = error.message || "Could not save the draft.";
          notice?.cancel();
          setStatus(message);
          setError(message);
        }
      }
    });

    return function disposeAutosave() {
      isMounted = false;
      notice?.dispose();
      noticeRef.current = null;
      controllerRef.current?.dispose();
      controllerRef.current = null;
    };
  }, [isEnabled]);

  useEffect(() => {
    if (!isEnabled) {
      return undefined;
    }

    noticeRef.current?.changed(form);
    controllerRef.current?.schedule(form);

    return undefined;
  }, [form, isEnabled]);

  async function flush() {
    await controllerRef.current?.flush();
    noticeRef.current?.cancel();
  }

  async function cancelPending() {
    await controllerRef.current?.cancelPending();
    noticeRef.current?.cancel();
  }

  return { status, error, flush, cancelPending };
}

export default useFormAutosave
