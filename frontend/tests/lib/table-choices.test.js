import { describe, expect, it } from 'vitest'
import tableChoicesFor from '../../src/lib/table/table-choices.js'

const ROW = { id: 1, name: 'Jane Doe' }

function open() {
}

describe('tableChoicesFor', () => {
  it('uses the row choices when a table has them', () => {
    function getRowChoices() {
      return [{ label: 'Edit', onClick: open }]
    }

    expect(tableChoicesFor(undefined, getRowChoices, undefined)).toBe(getRowChoices)
  })

  it('opens action-only rows in the click menu without empty entries', () => {
    const choices = tableChoicesFor(() => [{ label: 'Upload', onClick: open }, false, null], undefined, undefined)

    expect(choices(ROW)).toEqual([{ label: 'Upload', onClick: open }])
  })

  it('leaves navigating rows to their navigate handler', () => {
    expect(tableChoicesFor(() => [{ label: 'Open', onClick: open }], undefined, open)).toBeNull()
  })

  it('has no menu when the table has no actions', () => {
    expect(tableChoicesFor(undefined, undefined, undefined)).toBeNull()
  })
})
