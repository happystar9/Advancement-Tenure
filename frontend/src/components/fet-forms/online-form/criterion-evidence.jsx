import { useRef, useState } from "react";
import { SMALL_SECONDARY_BUTTON } from "../../button-styles.js";

const LINK_BUTTON =
  "cursor-pointer text-xs font-semibold text-badger-600 hover:text-badger-800 disabled:cursor-not-allowed disabled:opacity-60";

function CriterionEvidence({ files, onAdd, onRemove, onView }) {
  const inputRef = useRef(null);
  const [isBusy, setIsBusy] = useState(false);
  const [error, setError] = useState("");

  async function run(action, fallback) {
    setIsBusy(true);
    setError("");

    try {
      await action();
    } catch (failure) {
      setError(failure.message || fallback);
    } finally {
      setIsBusy(false);
    }
  }

  function chooseFile(event) {
    const file = event.target.files?.[0];
    event.target.value = "";

    if (file) {
      run(() => onAdd(file), "Could not upload the evidence.");
    }
  }

  return (
    <div className="p-4 text-xs italic text-gray-500">
      <p>Additional evidence (PDF or Word):</p>
      {files.length > 0 ? (
        <ul className="mt-2 grid gap-1.5 not-italic">
          {files.map((file) => (
            <li
              key={file.id}
              className="flex items-center justify-between gap-3 rounded-lg border border-badger-100 bg-badger-50/50 px-3 py-2"
            >
              <span className="min-w-0 truncate text-sm text-badger-800">{file.name}</span>
              <span className="flex shrink-0 items-center gap-3">
                <button type="button" onClick={() => onView?.(file.docId)} className={LINK_BUTTON}>
                  View
                </button>
                {onRemove ? (
                  <button
                    type="button"
                    disabled={isBusy}
                    onClick={() => run(() => onRemove(file.id), "Could not remove the evidence.")}
                    className={LINK_BUTTON}
                  >
                    Remove
                  </button>
                ) : null}
              </span>
            </li>
          ))}
        </ul>
      ) : null}
      {onAdd ? (
        <>
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.docx"
            onChange={chooseFile}
            className="hidden"
          />
          <button
            type="button"
            disabled={isBusy}
            onClick={() => inputRef.current?.click()}
            className={`mt-2 ${SMALL_SECONDARY_BUTTON} not-italic`}
          >
            {isBusy ? "Saving..." : "Add evidence file"}
          </button>
        </>
      ) : null}
      {error ? <p role="alert" className="mt-1 not-italic text-red-700">{error}</p> : null}
    </div>
  );
}

export default CriterionEvidence;
