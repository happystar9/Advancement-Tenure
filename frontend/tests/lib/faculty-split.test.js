import { describe, expect, it } from 'vitest'
import { facultyFromReviewRows, otherFaculty } from '../../src/lib/admin/faculty-split.js'

describe('facultyFromReviewRows', () => {
  it('keeps one row per faculty member, keyed by faculty id with the review id kept', () => {
    const rows = facultyFromReviewRows([
      { id: 50, facultyId: 7, name: 'Ann' },
      { id: 51, facultyId: 7, name: 'Ann' },
      { id: 52, facultyId: 8, name: 'Ben' },
    ])

    expect(rows).toEqual([
      { id: 7, facultyId: 7, reviewId: 50, name: 'Ann' },
      { id: 8, facultyId: 8, reviewId: 52, name: 'Ben' },
    ])
  })
})

describe('otherFaculty', () => {
  it('leaves out anyone already in the top table so nobody is listed twice', () => {
    const top = facultyFromReviewRows([{ id: 50, facultyId: 7 }])
    const faculty = [{ id: 7, name: 'Ann' }, { id: '8', name: 'Ben' }]

    expect(otherFaculty(faculty, top)).toEqual([{ id: '8', name: 'Ben' }])
  })

  it('returns every faculty member when the top table is empty', () => {
    const faculty = [{ id: 7 }, { id: 8 }]

    expect(otherFaculty(faculty, [])).toEqual(faculty)
  })
})
