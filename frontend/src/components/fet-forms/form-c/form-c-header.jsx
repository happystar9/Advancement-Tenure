import { Field, StaticField } from '../form-fields.jsx'
import { lockedCourseFields } from '../../../lib/fet-forms/observation/observed-course-options.js'

function CourseOptionList({ id, options }) {
  return (
    <datalist id={id}>
      {options.map((option) => (
        <option key={option.id} value={option.label} />
      ))}
    </datalist>
  )
}

// The student count filled from the picked Banner section shows read only; changing the course unlocks it.
function ClassDetailFields({ values, locked, isReadOnly, onChange }) {
  return (
    <>
      {locked.numberOfStudents ? (
        <StaticField label="Number of Students" value={values.numberOfStudents} />
      ) : (
        <Field
          label="Number of Students"
          placeholder="e.g. 24"
          value={values.numberOfStudents}
          isReadOnly={isReadOnly}
          onChange={(value) => onChange('numberOfStudents', value)}
        />
      )}
      <Field
        label="Time / Room"
        placeholder="e.g. 9:00 AM, HU 210"
        value={values.dayTimeRoom}
        isReadOnly={isReadOnly}
        className="sm:col-span-2"
        onChange={(value) => onChange('dayTimeRoom', value)}
      />
    </>
  )
}

function FormCHeader({
  variant, values, reviewerName, isReadOnly, warnings, courseOptions = [], onChange, onCourseChange,
}) {
  const isClass = variant === 'class'
  const hasCourseOptions = !isReadOnly && courseOptions.length > 0

  return (
    <>
      <p className="mt-5 text-xs text-red-700">Fields marked with * are required to submit.</p>
      <div className="mt-3 grid overflow-hidden rounded-xl border border-badger-200 sm:grid-cols-3">
        <StaticField label="Faculty Name" value={values.facultyName} />
        <StaticField label="Reviewer Name" value={reviewerName} />
        <Field
          label="Course Observed"
          placeholder={hasCourseOptions ? 'Pick a course or type one' : 'e.g. ENGL 1010'}
          inputId="course-observed"
          listId={hasCourseOptions ? 'course-observed-options' : undefined}
          value={values.courseObserved}
          isReadOnly={isReadOnly}
          isRequired
          isInvalid={Boolean(warnings?.courseObserved)}
          onChange={onCourseChange}
        />
        {hasCourseOptions ? <CourseOptionList id="course-observed-options" options={courseOptions} /> : null}
        {isClass ? (
          <ClassDetailFields
            values={values}
            locked={lockedCourseFields(values, courseOptions)}
            isReadOnly={isReadOnly}
            onChange={onChange}
          />
        ) : null}
      </div>
    </>
  )
}

export default FormCHeader
