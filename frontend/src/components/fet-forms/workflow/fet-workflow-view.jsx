import { PAGE_SHELL_CLASS } from '../../landing/faculty-overview-back.jsx'
import FetColorLegend from './fet-color-legend.jsx'
import FetLearnLinks from './fet-learn-links.jsx'
import FetTeamGraphic from './fet-team-graphic.jsx'
import FetWorkflow from './fet-workflow.jsx'

function FetWorkflowView({
  team,
  isLead,
  currentStepId,
  workflow,
  observations,
  comprehensive,
  responses,
  responsePeople,
  onSelect,
  openingId = '',
  onOpenLearnReviews,
  onOpenLearnFet,
}) {
  return (
    <div className={PAGE_SHELL_CLASS}>
      <div className="grid gap-6">
        <div className="flex flex-wrap items-start gap-3 px-1">
          <FetLearnLinks isLead={isLead} onOpenLearnReviews={onOpenLearnReviews} onOpenLearnFet={onOpenLearnFet} />
        </div>
        <FetTeamGraphic team={team} />
        <div>
          <div className="flex justify-end px-1">
            <FetColorLegend />
          </div>
          <FetWorkflow
            onSelect={onSelect}
            openingId={openingId}
            currentStepId={currentStepId}
            workflow={workflow}
            observations={observations.observations}
            comprehensive={comprehensive.record}
            responses={responses}
            responsePeople={responsePeople}
            isLead={isLead}
            team={team}
          />
        </div>
      </div>
    </div>
  )
}

export default FetWorkflowView
