import InfoButton from '../../info-button.jsx'

const RATING_INFO_TEXT =
  'Meets Expectations is the benchmark. The faculty member meets the criterion as set by the master syllabus, the department overseeing the course, and the college. Faculty can be advanced and tenured with this rating. Evidence on the form must support it.\n\n' +
  'Exceeds Expectations is used only when the faculty member significantly goes beyond those standards. It is not the default for every criterion.\n\n' +
  'Does Not Meet Expectations means the faculty member is not meeting the criterion as set by the master syllabus, the department, and the college, and significant improvement is needed.'

function RatingInfoButton() {
  return (
    <InfoButton
      label="What each rating means"
      title="Explanation of ratings"
      text={RATING_INFO_TEXT}
      panelClassName="w-80"
      buttonClassName="cursor-pointer border-badger-200 bg-white text-badger-700 hover:bg-badger-50"
    />
  )
}

function ImpressionAddendum() {
  return (
    <aside className="rounded-xl border border-badger-100 bg-badger-50 p-5 text-xs leading-5 text-gray-600">
      <h3 className="text-center font-semibold text-badger-800">
        Addendum: Explanation of Ratings
      </h3>
      <p className="mt-3">
        <strong className="text-badger-800">Meets Expectations:</strong> The teacher
        meets all expectations for the criteria as set by the master syllabus,
        the department overseeing the course, and the college. This rating
        is the benchmark for each teacher and course.
      </p>
      <p className="mt-2">
        <strong className="text-badger-800">Exceeds Expectations:</strong> The
        teacher exceeds the expectations as set by the master syllabus, the
        department overseeing the course, and the college. This should only be
        used when a teacher significantly goes beyond expectations.
      </p>
      <p className="mt-2">
        <strong className="text-badger-800">Does Not Meet Expectations:</strong> The
        teacher is not meeting expectations for the criteria as set by the
        master syllabus, the department overseeing the course, and the college.
      </p>
    </aside>
  )
}

export { RatingInfoButton }
export default ImpressionAddendum
