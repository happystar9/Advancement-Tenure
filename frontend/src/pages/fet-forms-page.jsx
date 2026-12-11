import { useRef, useState } from 'react'
import { Navigate, useNavigate, useSearchParams } from 'react-router-dom'
import AssignedTeamGate from '../components/fet-forms/workflow/assigned-team-gate.jsx'
import FetNoTeamView from '../components/fet-forms/workflow/fet-no-team-view.jsx'
import FetTaskView from '../components/fet-forms/workflow/fet-task-view.jsx'
import FetWorkflowView from '../components/fet-forms/workflow/fet-workflow-view.jsx'

import useAssignedTeam from '../hooks/fet-forms/page/use-assigned-team.js'
import useFetWorkflow from '../hooks/fet-forms/page/use-fet-workflow.js'
import useFetFormsPaths from '../hooks/fet-forms/page/use-fet-forms-paths.js'
import usePrepareStep from '../hooks/fet-forms/page/use-prepare-step.js'
import useComprehensiveReview from '../hooks/fet-forms/forms/use-comprehensive-review.js'
import useLetterResponses from '../hooks/fet-forms/letter/use-letter-responses.js'
import useObservations from '../hooks/fet-forms/observation/use-observations.js'
import useDocActions from '../hooks/docs/use-doc-actions.js'
import useSearchParamEdit from '../hooks/use-search-param-edit.js'
import useToast from '../hooks/use-toast.js'
import useDelayedFlag from '../hooks/use-delayed-flag.js'

const FET_VIEWS = new Set([
  'faculty',
  'prepare-comprehensive',
  'observation',
  'comprehensive',
  'letter',
  'packet',
])

const PREPARE_TILES = new Set(['faculty', 'prepare-comprehensive'])

function FetFormsPage() {
  const setup = useAssignedTeam()
  const { assigned, team, viewer, reviewId } = setup
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const editSearchParams = useSearchParamEdit()
  const requestedView = searchParams.get('view')
  const view = FET_VIEWS.has(requestedView) ? requestedView : ''
  const paths = useFetFormsPaths(searchParams)
  const observations = useObservations(reviewId, viewer)
  const comprehensive = useComprehensiveReview(reviewId, viewer)
  const letterResponses = useLetterResponses(reviewId, viewer)
  const { previewDoc } = useDocActions()
  const prepareStep = usePrepareStep({ reviewId, viewer, team })
  const showToast = useToast()
  const { workflow } = useFetWorkflow(reviewId, viewer.facultyId, viewer)
  const isLead = viewer.roleName === 'fet_lead'
  const [openingTileId, setOpeningTileId] = useState('')
  const isOpeningRef = useRef(false)
  const isOpeningShown = useDelayedFlag(Boolean(openingTileId))

  async function savePreparedTile(tileId) {
    if (!PREPARE_TILES.has(tileId)) {
      return true
    }

    isOpeningRef.current = true
    setOpeningTileId(tileId)

    try {
      await prepareStep.markPrepared(tileId)
      return true
    } catch (failure) {
      showToast?.(failure.message || 'Could not save this preparation step.')
      return false
    } finally {
      isOpeningRef.current = false
      setOpeningTileId('')
    }
  }

  async function openTile(tileId) {
    if (isOpeningRef.current) {
      return
    }

    const isSaved = await savePreparedTile(tileId)

    if (!isSaved) {
      return
    }

    if (tileId === 'observation') {
      navigate(paths.observationPath)
      return
    }

    if (tileId === 'comprehensive') {
      navigate(paths.comprehensivePath)
      return
    }

    editSearchParams({ set: { view: tileId } })
  }

  function closeTile() {
    editSearchParams({ remove: ['view'] })
  }

  function openLearnFet(topicId) {
    editSearchParams({ set: { view: 'learn-fet', topic: topicId } })
  }

  function openLearnReviews() {
    editSearchParams({ set: { view: 'learn' } })
  }

  function assignedView() {
    if (view === 'observation') {
      return <Navigate to={paths.observationPath} replace />
    }

    if (view === 'comprehensive') {
      return <Navigate to={paths.comprehensivePath} replace />
    }

    if (view) {
      return (
        <FetTaskView
          view={view}
          team={team}
          viewer={viewer}
          paths={paths}
          reviewerName={assigned.viewer?.name || ''}
          observations={observations}
          comprehensive={comprehensive}
          previewDoc={previewDoc}
          onBack={closeTile}
        />
      )
    }

    return (
      <FetWorkflowView
        team={team}
        isLead={isLead}
        currentStepId={workflow?.currentStepId ?? ''}
        workflow={workflow}
        observations={observations}
        comprehensive={comprehensive}
        responses={letterResponses.responses}
        responsePeople={letterResponses.people}
        onSelect={openTile}
        openingId={isOpeningShown ? openingTileId : ''}
        onOpenLearnReviews={openLearnReviews}
        onOpenLearnFet={openLearnFet}
      />
    )
  }

  return (
    <AssignedTeamGate
      setup={setup}
      noTeamView={(
        <FetNoTeamView isLead={isLead} onOpenLearnReviews={openLearnReviews} onOpenLearnFet={openLearnFet} />
      )}
    >
      {assignedView}
    </AssignedTeamGate>
  )
}

export default FetFormsPage
