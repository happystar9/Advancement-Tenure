import FetColorLegend from '../fet-forms/workflow/fet-color-legend.jsx'
import { PathArrow } from '../landing/landing-path.jsx'
import PathReturnConnector from '../landing/path-return-connector.jsx'
import useAtPacket from '../../hooks/atc/use-at-packet.js'
import AdminFetCard from './admin-fet-card.jsx'
import AdminReviewersGraphic from './admin-reviewers-graphic.jsx'
import AdminStepCard from './admin-step-card.jsx'
import TeamProgressHeading, { TeamNotFound } from './team-progress-heading.jsx'

// Three tiles a row, like the FET steps: FET progress, then the administrative steps in order.
const ROW_SIZE = 3
const ROW_GRID =
  'grid items-stretch grid-cols-1 lg:grid-cols-[minmax(0,1fr)_4rem_minmax(0,1fr)_4rem_minmax(0,1fr)]'

const ADMIN_LEGEND = [
  { id: 'current', detail: 'Dark outline = Current step', swatch: 'border-2 border-badger-800 bg-white' },
  { id: 'done', detail: 'Green = Completed', swatch: 'border border-green-200 bg-green-50' },
  { id: 'idle', detail: 'Grey = Not started yet', swatch: 'border border-gray-200 bg-gray-50' },
]

function reviewerLabel(step) {
  if (step.isCurrent) {
    return 'Reviewing now'
  }

  return step.isDone ? step.decision : 'Recommendation'
}

// The A&T, Provost, and President cards above the steps, in the order the packet reaches them.
function adminReviewers(steps) {
  return steps
    .filter((step) => step.reviewer)
    .map((step) => ({
      id: step.id,
      name: step.reviewer,
      label: reviewerLabel(step),
      isCurrent: step.isCurrent,
      isDone: step.isDone,
      isNegative: step.isNegative,
    }))
}

function useForwardAction(team, viewer, canForward) {
  const packet = useAtPacket(team.reviewId, viewer)

  return canForward ? packet : null
}

function stepTiles(team, steps, forward, onOpenFetProgress) {
  const fetTile = {
    id: 'fet',
    isReached: true,
    node: <AdminFetCard team={team} onOpen={onOpenFetProgress} />,
  }

  return [
    fetTile,
    ...steps.map((step) => ({ id: step.id, isReached: step.isReached, node: <AdminStepCard step={step} forward={forward} /> })),
  ]
}

function tileRows(tiles) {
  const rows = []

  for (let start = 0; start < tiles.length; start += ROW_SIZE) {
    rows.push(tiles.slice(start, start + ROW_SIZE))
  }

  return rows
}

function StepRow({ tiles, label }) {
  return (
    <ol aria-label={label} className={ROW_GRID}>
      {tiles.flatMap(function renderTile(tile, index) {
        const card = (
          <li key={tile.id} className="h-full">
            {tile.node}
          </li>
        )

        if (index === 0) {
          return [card]
        }

        return [
          <li key={`arrow-${tile.id}`} aria-hidden="true" className="h-full">
            <PathArrow isLarge isDark={tile.isReached} />
          </li>,
          card,
        ]
      })}
    </ol>
  )
}

function AdminSteps({ team, steps, forward, onOpenFetProgress }) {
  const rows = tileRows(stepTiles(team, steps, forward, onOpenFetProgress))

  return (
    <div>
      {rows.map(function renderRow(tiles, index) {
        const nextRow = rows[index + 1]

        return (
          <div key={tiles[0].id}>
            <StepRow tiles={tiles} label={index === 0 ? 'Review steps' : 'Review steps, continued'} />
            {nextRow ? <PathReturnConnector isDark={Boolean(nextRow[0].isReached)} /> : null}
          </div>
        )
      })}
    </div>
  )
}

function AdminTeamProgress({ team, viewer, isLoading = false, canForward = false, onOpenFetProgress }) {
  if (!team) {
    return <TeamNotFound isLoading={isLoading} message="This review could not be found." />
  }

  return (
    <AdminTeamProgressBody team={team} viewer={viewer} canForward={canForward} onOpenFetProgress={onOpenFetProgress} />
  )
}

function AdminTeamProgressBody({ team, viewer, canForward, onOpenFetProgress }) {
  const forward = useForwardAction(team, viewer, canForward && !team.endedEarlyAt)
  const steps = team.adminSteps ?? []

  return (
    <div className="grid gap-6">
      <TeamProgressHeading team={team} fallbackTitle="Administrative progress" />
      <AdminReviewersGraphic team={team} reviewers={adminReviewers(steps)} />
      <section>
        <div className="mb-4 flex items-center justify-between px-1">
          <h2 className="text-sm text-gray-700">Review steps</h2>
          <FetColorLegend items={ADMIN_LEGEND} />
        </div>
        <AdminSteps team={team} steps={steps} forward={forward} onOpenFetProgress={onOpenFetProgress} />
      </section>
    </div>
  )
}

export default AdminTeamProgress
