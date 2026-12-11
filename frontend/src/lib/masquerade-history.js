function historyIndex() {
  const idx = window.history.state?.idx

  return typeof idx === 'number' ? idx : 0
}

function goToHistoryIndex(target) {
  const delta = target - historyIndex()

  if (delta === 0) {
    return Promise.resolve()
  }

  return new Promise((resolve) => {
    const timer = window.setTimeout(finish, 300)

    function finish() {
      window.clearTimeout(timer)
      window.removeEventListener('popstate', onPop, true)
      resolve()
    }

    function onPop() {
      finish()
    }

    window.addEventListener('popstate', onPop, true)
    window.history.go(delta)
  })
}

async function rewindPastMasquerade(floor) {
  if (typeof floor !== 'number') {
    return 'push'
  }

  if (floor > 0) {
    await goToHistoryIndex(floor - 1)

    return 'push'
  }

  const hasLaterEntries = historyIndex() > 0

  await goToHistoryIndex(0)

  return hasLaterEntries ? 'replace-then-push' : 'replace'
}

async function leaveMasquerade(switchRole, navigate, floor, returnTo, clearSession) {
  await switchRole('admin', null, {
    facultyId: null,
    staffId: null,
    reviewId: null,
    dossierId: null,
  })

  clearSession()

  const action = await rewindPastMasquerade(floor)

  openAdminHome(navigate, returnTo, action)
}

function openAdminHome(navigate, returnTo, action) {
  if (action === 'replace') {
    navigate(returnTo, { replace: true })

    return
  }

  if (action === 'replace-then-push') {
    navigate(returnTo, { replace: true })
    navigate(returnTo)

    return
  }

  navigate(returnTo)
}

export { goToHistoryIndex, historyIndex, leaveMasquerade }
