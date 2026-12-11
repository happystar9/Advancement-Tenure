import { Field, StaticField } from '../form-fields.jsx'

function FormHeader({ values = {}, isReadOnly, showReviewerName = true, onChange }) {
  const columns = showReviewerName ? "sm:grid-cols-3" : "sm:grid-cols-2"

  return (
    <div className={`mt-5 grid overflow-hidden rounded-xl border border-badger-200 ${columns}`}>
      <StaticField
        label="Faculty Member Being Reviewed:"
        value={values.facultyName} />
      <StaticField
        label="Review Type:"
        value={values.undergoing} />
      {showReviewerName ? (
        <Field
          label="Reviewer Name:"
          value={values.reviewerName}
          isReadOnly={isReadOnly}
          onChange={(value) => onChange("reviewerName", value)} />
      ) : null}
    </div>
  );
}

export default FormHeader
