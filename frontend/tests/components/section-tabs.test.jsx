import { afterEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import SectionTabs from '../../src/components/section-tabs.jsx'

const TABS = [
  { id: 'mou', label: 'MOUs/LOAs', count: 3 },
  { id: 'annual', label: 'Annual Evaluations', count: 0 },
  { id: 'action-plan', label: 'Action Plans' },
]

const DETAIL_TABS = [{ id: 7, name: 'Casey Doe' }]

afterEach(() => {
  cleanup()
})

function renderTabs(props = {}) {
  const onChange = vi.fn()

  render(
    <SectionTabs
      tabs={TABS}
      activeId="mou"
      onChange={onChange}
      detailTabs={DETAIL_TABS}
      onDetailChange={vi.fn()}
      onDetailClose={vi.fn()}
      {...props}
    />,
  )

  return onChange
}

describe('SectionTabs', () => {
  it('puts the section tabs and opened people in one row', () => {
    renderTabs()

    expect(screen.getAllByRole('list')).toHaveLength(1)
    expect(screen.getByRole('button', { name: /MOUs\/LOAs/ })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Casey Doe' })).toBeTruthy()
  })

  it('shows a count badge only on tabs that have a count, including zero', () => {
    renderTabs()

    expect(screen.getByLabelText('3 needed')).toBeTruthy()
    expect(screen.getByLabelText('0 needed')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Action Plans' }).textContent).toBe('Action Plans')
  })

  it('marks the section tab current only while no person is open', () => {
    renderTabs({ activeDetailId: 7 })
    expect(screen.getByRole('button', { name: /MOUs\/LOAs/ }).getAttribute('aria-current')).toBeNull()
    expect(screen.getByRole('button', { name: 'Casey Doe' }).getAttribute('aria-current')).toBe('page')
    cleanup()

    renderTabs()
    expect(screen.getByRole('button', { name: /MOUs\/LOAs/ }).getAttribute('aria-current')).toBe('page')
  })

  it('reports the clicked section and renders trailing content', () => {
    const onChange = renderTabs({ trailing: <span>Toggle here</span> })

    fireEvent.click(screen.getByRole('button', { name: /Annual Evaluations/ }))

    expect(onChange).toHaveBeenCalledWith('annual')
    expect(screen.getByText('Toggle here')).toBeTruthy()
  })
})
