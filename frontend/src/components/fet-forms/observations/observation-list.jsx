import { observerName } from "../../../lib/fet-forms/shared/form-review-helpers.js";
import DueStamp from "../due-stamp.jsx";
import { formCTypeLabel } from "../../../lib/fet-forms/form-c-types.js";
import { observationFormType } from "../../../lib/fet-forms/forms/form-c-payload.js";
import { TEXT_BUTTON } from "../../button-styles.js";
import FormRecordRow from "../form-landing/form-record-row.jsx";
import { openRecord } from "../../../lib/fet-forms/open-record.js";

function ObservationList({
  observations,
  roster,
  dueDate,
  isDueOverdue = false,
  onView,
  onViewFile,
  title = "Existing course observations",
  emptyMessage = "",
}) {
  if (observations.length === 0) {
    if (!emptyMessage) {
      return (
        <p className="mt-4 text-sm text-gray-500">No course observations on file.</p>
      );
    }

    return (
      <div className="mt-4">
        <p className="text-sm font-medium text-badger-800">{title}</p>
        <p className="mt-2 text-sm text-gray-500">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className="mt-4">
      <p className="text-sm font-medium text-badger-800">{title}</p>
      <div className="mt-2 rounded-xl border border-badger-100 bg-badger-50/35 px-4 py-3">
        <ul className="grid gap-2">
          {observations.map((observation) => {
            const isDraft = observation.status !== "submitted";
            const meta = [
              formCTypeLabel(observationFormType(observation)),
              observation.courseObserved || "Course not set",
              observation.observedOn || null,
            ]
              .filter(Boolean)
              .join(" · ");

            return (
              <FormRecordRow
                key={observation.id}
                as="li"
                className="flex items-center justify-between gap-4 rounded-xl border border-badger-100 bg-white px-4 py-3 text-sm"
                title={observerName(observation, roster)}
                meta={meta}
                details={isDraft ? <DueStamp value={dueDate} isOverdue={isDueOverdue} className="mt-1" /> : null}
                record={observation}
                actionLabel={isDraft ? "Edit draft" : "View"}
                actionClassName={
                  isDraft
                    ? "cursor-pointer rounded-xl bg-badger-700 px-3 py-1.5 text-sm font-semibold text-white hover:bg-badger-800"
                    : TEXT_BUTTON
                }
                onAction={() => openRecord(observation, onView, onViewFile)}
              />
            );
          })}
        </ul>
      </div>
    </div>
  );
}

export default ObservationList
