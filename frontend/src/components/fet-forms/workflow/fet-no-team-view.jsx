import { PAGE_SHELL_CLASS } from '../../landing/faculty-overview-back.jsx'
import FetColorLegend from './fet-color-legend.jsx'
import FetLearnLinks from './fet-learn-links.jsx'
import FetTeamGraphic from './fet-team-graphic.jsx'

function FetNoTeamView({ isLead, onOpenLearnReviews, onOpenLearnFet }) {
  return (
    <div className={PAGE_SHELL_CLASS}>
      <div className="grid gap-6">
        <div className="flex flex-wrap items-center justify-between gap-3 px-1">
          <div className="flex flex-wrap items-center gap-3">
            <FetLearnLinks
              isLead={isLead}
              onOpenLearnReviews={onOpenLearnReviews}
              onOpenLearnFet={onOpenLearnFet}
            />
          </div>
          <FetColorLegend />
        </div>
        <FetTeamGraphic team={null} />
        <p role="status" className="text-center text-sm text-gray-600">
          You are not assigned to a Faculty Evaluation Team.
        </p>
      </div>
    </div>
  )
}

export default FetNoTeamView
