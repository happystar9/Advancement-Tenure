import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import createFormAutosave from '../../src/lib/fet-forms/forms/create-form-autosave.js'

const DELAY = 800

let save
let autosave

beforeEach(() => {
  vi.useFakeTimers()
  save = vi.fn(async () => {})
  autosave = createFormAutosave(save, DELAY)
})

afterEach(() => {
  vi.useRealTimers()
})

function loadForm() {
  autosave.schedule({ text: 'loaded' })
}

describe('createFormAutosave', () => {
  it('does not save the form as it first loads', () => {
    loadForm()
    vi.advanceTimersByTime(DELAY * 2)

    expect(save).not.toHaveBeenCalled()
  })

  it('saves an edit after the delay', () => {
    loadForm()
    autosave.schedule({ text: 'a' })

    vi.advanceTimersByTime(DELAY - 1)
    expect(save).not.toHaveBeenCalled()

    vi.advanceTimersByTime(1)
    expect(save).toHaveBeenCalledWith({ text: 'a' })
  })

  it('combines quick edits into one save with the latest values', () => {
    loadForm()
    autosave.schedule({ text: 'a' })
    vi.advanceTimersByTime(DELAY / 2)
    autosave.schedule({ text: 'ab' })
    vi.advanceTimersByTime(DELAY / 2)
    autosave.schedule({ text: 'abc' })
    vi.advanceTimersByTime(DELAY)

    expect(save).toHaveBeenCalledTimes(1)
    expect(save).toHaveBeenCalledWith({ text: 'abc' })
  })

  it('saves a pending edit right away on flush', async () => {
    loadForm()
    autosave.schedule({ text: 'leaving' })

    await autosave.flush()

    expect(save).toHaveBeenCalledWith({ text: 'leaving' })

    vi.advanceTimersByTime(DELAY * 2)
    expect(save).toHaveBeenCalledTimes(1)
  })

  it('waits for a save already in progress on flush', async () => {
    let finishSave
    save.mockImplementation(() => new Promise((resolve) => {
      finishSave = resolve
    }))
    loadForm()
    autosave.schedule({ text: 'a' })
    vi.advanceTimersByTime(DELAY)

    let isFlushed = false
    const flushing = autosave.flush().then(() => {
      isFlushed = true
    })

    await Promise.resolve()
    expect(isFlushed).toBe(false)

    finishSave()
    await flushing
    expect(isFlushed).toBe(true)
  })

  it('drops pending edits and ignores new ones after cancelPending', async () => {
    loadForm()
    autosave.schedule({ text: 'a' })

    await autosave.cancelPending()
    autosave.schedule({ text: 'b' })
    vi.advanceTimersByTime(DELAY * 2)
    await autosave.flush()

    expect(save).not.toHaveBeenCalled()
  })

  it('never saves after dispose', async () => {
    loadForm()
    autosave.schedule({ text: 'a' })

    autosave.dispose()
    autosave.schedule({ text: 'b' })
    vi.advanceTimersByTime(DELAY * 2)
    await autosave.flush()

    expect(save).not.toHaveBeenCalled()
  })
})
