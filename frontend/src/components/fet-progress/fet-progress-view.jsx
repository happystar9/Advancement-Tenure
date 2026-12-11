import { useSearchParams } from 'react-router-dom'
import { FACULTY_PAGE_CLASS } from '../landing/faculty-overview-back.jsx'
import LandingBackButton from '../landing/landing-back-button.jsx'
import AdminStepView from './admin-step-view.jsx'
import AdminTeamProgress from './admin-team-progress.jsx'
import EndedEarlyBanner from './ended-early-banner.jsx'
import FetTeamProgress from './fet-team-progress.jsx'
import {
  ADMIN_PROGRESS_VIEW,
  adminProgressReturnParams,
  fetProgressFromAdminParams,
  findTeam,
  progressBackLabel,
  progressBackView,
} from '../../lib/fet-progress/fet-team-actions.js'

const STEP_PARAM = 'step'
const STEP_FROM_PARAM = 'stepFrom'

function BackHeader({ onBack, backLabel }) {
  return <LandingBackButton onClick={onBack} label={backLabel} />
}

function useStepParam() {
  const [searchParams, setSearchParams] = useSearchParams()

  function setParam(next, name, value) {
    if (value) {
      next.set(name, value)
    } else {
      next.delete(name)
    }
  }

  // fromStepId remembers the page that opened this one, so Back returns there instead of to the steps.
  function setStep(stepId, fromStepId = '') {
    const next = new URLSearchParams(searchParams)

    setParam(next, STEP_PARAM, stepId)
    setParam(next, STEP_FROM_PARAM, stepId ? fromStepId : '')
    setSearchParams(next)
  }

  const fromStepId = searchParams.get(STEP_FROM_PARAM) || ''

  return {
    stepId: searchParams.get(STEP_PARAM) || '',
    setStep,
    goBack: () => setStep(fromStepId),
    backLabel: fromStepId ? 'Back' : 'Back to review steps',
  }
}

// Back from a FET progress opened off the administrative progress returns there; otherwise to the list.
function useProgressBack(searchParams, onBack) {
  const [, setSearchParams] = useSearchParams()
  const adminReturn = adminProgressReturnParams(searchParams)

  return {
    goBack: adminReturn ? () => setSearchParams(adminReturn) : () => onBack(progressBackView(searchParams)),
    backLabel: adminReturn ? 'Back to Administrative progress' : progressBackLabel(searchParams),
    openFetProgress: () => setSearchParams(fetProgressFromAdminParams(searchParams)),
  }
}

function FetProgressView({
  fet,
  viewer,
  searchParams,
  onBack,
  canEditDueDates,
  canForward = false,
  canOpenSteps = false,
  Header = BackHeader,
}) {
  const team = findTeam(fet.teams, searchParams.get('team'))
  const isAdminProgress = searchParams.get('view') === ADMIN_PROGRESS_VIEW
  const step = useStepParam()
  const back = useProgressBack(searchParams, onBack)
  const isStepOpen = canOpenSteps && !isAdminProgress && Boolean(team) && Boolean(step.stepId)

  if (isStepOpen) {
    return (
      <div className={FACULTY_PAGE_CLASS}>
        <Header onBack={step.goBack} backLabel={step.backLabel} />
        <AdminStepView stepId={step.stepId} team={team} viewer={viewer} onOpenStep={step.setStep} />
      </div>
    )
  }

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <Header onBack={back.goBack} backLabel={back.backLabel} />
      <EndedEarlyBanner team={team} />
      {isAdminProgress ? (
        <AdminTeamProgress team={team} viewer={viewer} isLoading={fet.isTeamsLoading} canForward={canForward}
          onOpenFetProgress={back.openFetProgress} />
      ) : (
        <FetTeamProgress team={team} viewer={viewer} isLoading={fet.isTeamsLoading} canEditDueDates={canEditDueDates}
          onSelectStep={canOpenSteps ? (stepId) => step.setStep(stepId) : undefined} />
      )}
    </div>
  )
}

export default FetProgressView
