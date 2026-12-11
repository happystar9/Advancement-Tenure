import { afterEach, describe, expect, it, vi } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import RequireAuth from '../../src/routing/require-auth.jsx'
import useAuthMe from '../../src/hooks/login/use-auth-me.js'

vi.mock('../../src/hooks/login/use-auth-me.js', () => ({ default: vi.fn() }))

afterEach(() => {
  cleanup()
})

function renderProtectedPage() {
  render(
    <MemoryRouter initialEntries={['/home']}>
      <Routes>
        <Route path="/login" element={<p>Login page</p>} />
        <Route element={<RequireAuth />}>
          <Route path="/home" element={<p>Home page</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  )
}

describe('RequireAuth', () => {
  it('shows loading while the user is being checked', () => {
    useAuthMe.mockReturnValue({ isLoading: true, data: undefined })
    renderProtectedPage()

    expect(screen.getByText('Loading...')).toBeTruthy()
    expect(screen.queryByText('Home page')).toBeNull()
    expect(screen.queryByText('Login page')).toBeNull()
  })

  it('sends a signed-out user to login', () => {
    useAuthMe.mockReturnValue({ isLoading: false, data: null })
    renderProtectedPage()

    expect(screen.getByText('Login page')).toBeTruthy()
    expect(screen.queryByText('Home page')).toBeNull()
  })

  it('shows the page to a signed-in user', () => {
    useAuthMe.mockReturnValue({ isLoading: false, data: { activeRole: 'dean' } })
    renderProtectedPage()

    expect(screen.getByText('Home page')).toBeTruthy()
  })
})
