function courseLabel(course) {
  return [course.code, course.title].filter(Boolean).join(' ')
}

// Sections from the most recent term that has started. The courses list arrives newest first.
function currentTermCourses(courses) {
  const latestTerm = courses?.[0]?.termCode

  if (!latestTerm) {
    return []
  }

  return courses.filter((course) => course.termCode === latestTerm)
}

function observedCourseOptions(courses) {
  return currentTermCourses(courses).map((course) => ({
    id: course.id,
    label: courseLabel(course),
    numberOfStudents: course.enrollment == null ? '' : String(course.enrollment),
  }))
}

function matchingOption(options, value) {
  return (options ?? []).find((option) => option.label === value)
}

const BANNER_FIELDS = ['numberOfStudents']

// Which class details hold Banner values for the picked section, so the form shows them read only.
function lockedCourseFields(form, options) {
  const match = matchingOption(options, form.courseObserved)
  const locked = {}

  BANNER_FIELDS.forEach((field) => {
    locked[field] = Boolean(match?.[field]) && form[field] === match[field]
  })

  return locked
}

// Picking a listed section fills its Banner details; moving off one clears the details it filled.
function pickObservedCourse(form, value, options, hasClassDetails) {
  const next = { ...form, courseObserved: value }

  if (!hasClassDetails) {
    return next
  }

  const previous = lockedCourseFields(form, options)
  const match = matchingOption(options, value)

  BANNER_FIELDS.forEach((field) => {
    if (match?.[field]) {
      next[field] = match[field]
    } else if (previous[field]) {
      next[field] = ''
    }
  })

  return next
}

export { lockedCourseFields, observedCourseOptions, pickObservedCourse }
