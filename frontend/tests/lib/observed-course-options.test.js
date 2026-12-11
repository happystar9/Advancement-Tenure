import { describe, expect, it } from 'vitest'
import {
  lockedCourseFields,
  observedCourseOptions,
  pickObservedCourse,
} from '../../src/lib/fet-forms/observation/observed-course-options.js'

const COURSES = [
  { id: '202640-101', termCode: '202640', code: 'ENGL 1010-01', title: 'Intro Writing', enrollment: 24 },
  { id: '202640-102', termCode: '202640', code: 'ENGL 2010-02', title: 'Argument', enrollment: null },
  { id: '202620-55', termCode: '202620', code: 'ENGL 1010-03', title: 'Intro Writing', enrollment: 20 },
]
const PICKED = 'ENGL 1010-01 Intro Writing'
const EMPTY_FORM = { courseObserved: '', numberOfStudents: '', dayTimeRoom: '' }

describe('observedCourseOptions', () => {
  it('lists only the most recent term with its enrollment', () => {
    expect(observedCourseOptions(COURSES)).toEqual([
      { id: '202640-101', label: PICKED, numberOfStudents: '24' },
      { id: '202640-102', label: 'ENGL 2010-02 Argument', numberOfStudents: '' },
    ])
  })

  it('is empty when there are no courses', () => {
    expect(observedCourseOptions([])).toEqual([])
    expect(observedCourseOptions(undefined)).toEqual([])
  })
})

describe('pickObservedCourse', () => {
  const options = observedCourseOptions(COURSES)

  it('fills the student count when a listed section is picked', () => {
    expect(pickObservedCourse(EMPTY_FORM, PICKED, options, true)).toEqual({
      ...EMPTY_FORM, courseObserved: PICKED, numberOfStudents: '24',
    })
  })

  it('keeps a typed count when nothing was picked', () => {
    const form = { ...EMPTY_FORM, numberOfStudents: '9', dayTimeRoom: 'Lab' }

    expect(pickObservedCourse(form, 'ENGL', options, true)).toEqual({ ...form, courseObserved: 'ENGL' })
  })

  it('clears the count a picked section filled when the course is changed by hand', () => {
    const picked = pickObservedCourse(EMPTY_FORM, PICKED, options, true)

    expect(pickObservedCourse(picked, 'ENGL 1010', options, true)).toEqual({ ...EMPTY_FORM, courseObserved: 'ENGL 1010' })
  })

  it('skips the count on forms without it', () => {
    expect(pickObservedCourse(EMPTY_FORM, PICKED, options, false)).toEqual({ ...EMPTY_FORM, courseObserved: PICKED })
  })
})

describe('lockedCourseFields', () => {
  const options = observedCourseOptions(COURSES)

  it('locks the count that came from the picked section', () => {
    const picked = pickObservedCourse(EMPTY_FORM, PICKED, options, true)

    expect(lockedCourseFields(picked, options)).toEqual({ numberOfStudents: true })
  })

  it('leaves the count open when Banner has no enrollment', () => {
    const picked = pickObservedCourse(EMPTY_FORM, 'ENGL 2010-02 Argument', options, true)

    expect(lockedCourseFields(picked, options)).toEqual({ numberOfStudents: false })
  })
})
