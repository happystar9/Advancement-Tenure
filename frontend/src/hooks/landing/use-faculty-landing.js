import { useState } from 'react'
import { markTrainingComplete } from '../../api/auth.js'
import { copyLandingParams } from '../../lib/landing/landing-params.js'

function useFacultyLanding(navigate, facultyId, searchParams) {
  const [showTutorial, setShowTutorial] = useState(true)
  const [skipModal, setSkipModal] = useState(false)
  const [pendingPath, setPendingPath] = useState(null)

  function navigateTo(to) {
    const [pathname, query] = to.split('?')
    const next = new URLSearchParams(query)

    if (searchParams) {
      copyLandingParams(next, searchParams)
    }

    next.delete('facultyId')
    next.delete('staffId')
    next.delete('reviewId')
    next.delete('dossierId')

    const built = next.toString()

    navigate(built ? `${pathname}?${built}` : pathname)
  }

  async function completeTraining() {
    await markTrainingComplete(facultyId).catch(() => {})
    setShowTutorial(false)
  }

  async function openTraining() {
    await completeTraining()
    navigateTo('/home?view=learn')
  }

  function go(to) {
    if (showTutorial) {
      setPendingPath(to)
      setSkipModal(true)
      return
    }

    setShowTutorial(false)
    navigateTo(to)
  }

  async function skipTutorial() {
    await completeTraining()
    setSkipModal(false)
    navigateTo(pendingPath)
  }

  function dismissSkipModal() {
    setSkipModal(false)
    setPendingPath(null)
  }

  async function goToTraining() {
    dismissSkipModal()
    await openTraining()
  }

  return {
    showTutorial,
    setShowTutorial,
    skipModal,
    openTraining,
    go,
    skipTutorial,
    dismissSkipModal,
    goToTraining,
  }
}

export default useFacultyLanding
