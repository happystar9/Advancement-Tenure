import { describe, expect, it } from 'vitest'
import { actionPlanCategory, actionPlanItems } from '../../src/lib/office-faculty/action-plan-folders.js'

const ACTION_PLAN = {
  id: 1,
  name: 'Action Plan for Faculty (Form E)',
  items: [{ id: 10, name: 'Form E' }],
  folders: [{ id: 4, name: 'Older notes', items: [{ id: 11, name: 'Notes' }], folders: [] }],
}

describe('actionPlanCategory', () => {
  it('finds the Action Plan section among the dossier categories', () => {
    const categories = [{ id: 2, name: 'Cover letter', folders: [] }, ACTION_PLAN]

    expect(actionPlanCategory(categories)).toBe(ACTION_PLAN)
  })

  it('is null when the dossier has not loaded its categories', () => {
    expect(actionPlanCategory(undefined)).toBeNull()
  })
})

describe('actionPlanItems', () => {
  it('lists every file in the section, including ones inside folders', () => {
    expect(actionPlanItems(ACTION_PLAN).map((item) => item.id)).toEqual([10, 11])
  })

  it('is empty before the dossier loads', () => {
    expect(actionPlanItems(null)).toEqual([])
  })
})
