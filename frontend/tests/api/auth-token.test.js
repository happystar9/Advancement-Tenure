import { afterEach, describe, expect, it, vi } from 'vitest'
import { apiFetch } from '../../src/api/auth-token.js'

function stubFetch() {
  const fetchMock = vi.fn(async () => new Response('{}'))

  vi.stubGlobal('fetch', fetchMock)

  return fetchMock
}

describe('apiFetch', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('sends the cross-site request header', async () => {
    const fetchMock = stubFetch()

    await apiFetch('/api/faculty', { method: 'POST' })

    const [, init] = fetchMock.mock.calls[0]

    expect(init.headers['X-Requested-With']).toBe('facultyreviews')
    expect(init.credentials).toBe('include')
  })

  it('keeps headers passed by the caller', async () => {
    const fetchMock = stubFetch()

    await apiFetch('/api/faculty', { method: 'POST', headers: { 'Content-Type': 'application/json' } })

    const [, init] = fetchMock.mock.calls[0]

    expect(init.headers['Content-Type']).toBe('application/json')
    expect(init.headers['X-Requested-With']).toBe('facultyreviews')
  })
})
