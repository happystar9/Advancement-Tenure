import FileDialog from '../docs/file-dialog.jsx'
import useCoursesTaught from '../../hooks/dossier/use-courses-taught.js'
import { SECONDARY_BUTTON } from '../button-styles.js'

function enrollmentText(course) {
  if (course.enrollment == null) {
    return ''
  }

  return course.enrollment === 1 ? '1 student' : `${course.enrollment} students`
}

function CourseRow({ course, isFirst }) {
  const enrollment = enrollmentText(course)

  return (
    <li className={`flex items-center justify-between gap-3 px-4 py-2.5 ${isFirst ? '' : 'border-t border-badger-100'}`}>
      <span className="min-w-0">
        <span className="block text-sm font-medium text-badger-800">{course.code}</span>
        {course.title ? <span className="mt-0.5 block text-xs text-gray-500">{course.title}</span> : null}
      </span>
      <span className="shrink-0 text-right text-xs text-gray-500">
        <span className="block">{course.term}</span>
        {enrollment ? <span className="mt-0.5 block">{enrollment}</span> : null}
      </span>
    </li>
  )
}

function CourseList({ courses, isLoading, hasError, errorMessage }) {
  if (isLoading) {
    return <p className="mt-4 text-sm text-gray-500">Loading courses...</p>
  }

  if (hasError) {
    return <p className="mt-4 text-sm text-red-700">{errorMessage || 'Could not load courses taught.'}</p>
  }

  if (courses.length === 0) {
    return <p className="mt-4 text-sm text-gray-500">No courses on file for the last three years.</p>
  }

  return (
    <ul className="mt-4 max-h-[60vh] overflow-y-auto rounded-xl border border-badger-100">
      {courses.map((course, index) => (
        <CourseRow key={course.id} course={course} isFirst={index === 0} />
      ))}
    </ul>
  )
}

function CoursesTaughtDialog({ facultyId, onClose }) {
  const { courses, isLoading, hasError, errorMessage } = useCoursesTaught(facultyId)

  return (
    <FileDialog
      title="Courses taught"
      description="Courses you taught in the past three years."
      onClose={onClose}
    >
      <CourseList courses={courses} isLoading={isLoading} hasError={hasError} errorMessage={errorMessage} />
      <div className="mt-5 flex justify-end">
        <button
          type="button"
          onClick={onClose}
          className={SECONDARY_BUTTON}
        >
          Close
        </button>
      </div>
    </FileDialog>
  )
}

export default CoursesTaughtDialog
