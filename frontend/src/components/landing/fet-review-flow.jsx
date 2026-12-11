import { Fragment } from 'react'
import InfoButton from '../info-button.jsx'
import FetColorLegend from '../fet-forms/workflow/fet-color-legend.jsx'
import BlockArrow from './block-arrow.jsx'
import LearnReviewsButton from './learn-reviews-button.jsx'
import FetTeamGraphic from '../fet-forms/workflow/fet-team-graphic.jsx'
import LandingCard from './landing-card.jsx'
import { reviewStepCaption, reviewStepChecks, reviewStepDues } from '../../lib/landing/review-step-card.js'

const STEP_ACTIONS = ['Send dossier', 'Send letter', 'Send response']

function StepRoster({ roster }) {
  if (!roster?.people?.length) {
    return null
  }

  return (
    <div className="text-xs text-gray-600">
      <p className="font-semibold text-badger-800">Faculty Evaluation Team (FET):</p>
      <ul className="mt-0.5 grid gap-0.5">
        {roster.people.map(function renderPerson(person) {
          return (
            <li key={person.id}>
              {person.name}
              {person.isLead ? ' (Lead)' : ''}
            </li>
          )
        })}
      </ul>
    </div>
  )
}

const OTHER_STEPS_TEXT =
  'The A&T Committee will interview you and make a recommendation. The Provost, and then the President, review that recommendation and make a recommendation to the Board of Trustees. The Board of Trustees makes the final decision. Review outcomes and salary adjustments only take effect on the final Effective Date.'

function OtherStepsInfo({ steps }) {
  if (!steps?.length) {
    return null
  }

  return (
    <InfoButton
      label="How the rest of the review works"
      title="This is how the rest of the review works"
      text={OTHER_STEPS_TEXT}
      panelClassName="w-80"
      buttonClassName="cursor-pointer border-badger-200 bg-white text-badger-700 hover:bg-badger-50"
    />
  )
}

function OpenFooter({ label }) {
  return (
    <span className="flex items-center gap-1 text-xs font-semibold text-badger-700">
      {label}
      <svg
        viewBox="0 0 24 24"
        className="h-3.5 w-3.5 shrink-0"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
      >
        <path d="M5 12h14" />
        <path d="M13 6l6 6-6 6" />
      </svg>
    </span>
  )
}

function StatusOnlyFooter({ laterSteps }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2">
      <span className="text-xs text-gray-400">Status only</span>
      <OtherStepsInfo steps={laterSteps} />
    </div>
  )
}

function StepCard({ step, onOpen }) {
  return (
    <LandingCard
      title={step.title}
      number={step.number}
      tone={step.tone || 'idle'}
      isCurrent={step.isCurrent}
      caption={reviewStepCaption(step)}
      captionTone={step.tone === 'done' ? 'positive' : 'muted'}
      dues={reviewStepDues(step)}
      checks={reviewStepChecks(step)}
      extra={step.roster?.people?.length ? <StepRoster roster={step.roster} /> : null}
      footer={onOpen ? <OpenFooter label={step.linkLabel || 'Open'} /> : <StatusOnlyFooter laterSteps={step.laterSteps} />}
      isStatic={!onOpen}
      onClick={onOpen ?? undefined}
    />
  )
}

function StepArrow({ label, isFilled }) {
  return (
    <li className="flex list-none flex-col items-center justify-center gap-1 px-1 lg:self-center">
      <p className={`text-center text-[11px] font-semibold ${isFilled ? 'text-badger-800' : 'text-gray-400'}`}>{label}</p>
      <BlockArrow className="hidden lg:flex" />
      <BlockArrow direction="down" className="h-10 lg:hidden" />
    </li>
  )
}

function readOnlySteps(steps) {
  return steps.map(function idleStep(step) {
    return {
      ...step,
      tone: 'idle',
      isCurrent: false,
      isSettled: false,
      status: 'No review active',
      lines: [],
      checklist: (step.checklist ?? []).map(function idleItem(item) {
        return { ...item, isDone: false }
      }),
    }
  })
}

function DurationRow({ steps }) {
  return (
    <div className="mt-5">
      <p className="text-xs font-semibold text-gray-500">Approximate time for each step</p>
      <ol className="mt-2 grid items-stretch gap-2 lg:grid-cols-[minmax(0,1fr)_5.5rem_minmax(0,1fr)_5.5rem_minmax(0,1fr)_5.5rem_minmax(0,1fr)]">
        {steps.map(function renderDuration(step, index) {
          return (
            <Fragment key={step.id}>
              {index > 0 ? <li className="hidden list-none lg:block" aria-hidden="true" /> : null}
              <li className="list-none px-1">
                <p className="text-[11px] font-semibold text-gray-500 lg:sr-only">{step.title}</p>
                <p className="text-xs font-semibold whitespace-nowrap text-badger-800">{step.duration}</p>
              </li>
            </Fragment>
          )
        })}
      </ol>
    </div>
  )
}

function timelineStatus(isReadOnly, currentStep) {
  if (isReadOnly) {
    return 'No review is active. This timeline is read only.'
  }

  if (currentStep) {
    return `Current step: ${currentStep.title}`
  }

  return 'Review complete'
}

function FetReviewFlow({
  title,
  steps,
  stepActions,
  hasActionPlan,
  onActionPlan,
  showTutorial,
  onTraining,
  team,
  onDashboard,
  isReadOnly = false,
}) {
  const shownSteps = isReadOnly ? readOnlySteps(steps) : steps
  const currentStep = shownSteps.find((step) => step.isCurrent)

  return (
    <div className="grid gap-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <LearnReviewsButton showTutorial={showTutorial} onTraining={onTraining} isCompact className="w-fit" />
          {hasActionPlan ? (
            <button
              type="button"
              onClick={onActionPlan}
              className="cursor-pointer rounded-xl border-2 border-badger-400 bg-orange-50 px-4 py-2.5 text-sm font-semibold text-badger-800 shadow-sm hover:border-badger-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500 focus-visible:ring-offset-2"
            >
              Open action plan
            </button>
          ) : null}
          <button
            type="button"
            onClick={onDashboard}
            className="cursor-pointer rounded-xl border-2 border-badger-200 bg-white px-4 py-2.5 text-sm font-semibold text-badger-700 hover:border-badger-500 hover:bg-badger-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500 focus-visible:ring-offset-2"
          >
            View Dashboard
          </button>
        </div>
        {team?.roster?.length ? <FetColorLegend /> : null}
      </div>
      <FetTeamGraphic team={team} />
      <section aria-label={title} aria-disabled={isReadOnly}>
        <h2 className="text-xl font-semibold text-badger-800">{title}</h2>
        <p className="mt-1 text-sm text-gray-600">{timelineStatus(isReadOnly, currentStep)}</p>
        <DurationRow steps={shownSteps} />
        <ol className={`mt-1 grid items-stretch gap-2 lg:grid-cols-[minmax(0,1fr)_5.5rem_minmax(0,1fr)_5.5rem_minmax(0,1fr)_5.5rem_minmax(0,1fr)] ${isReadOnly ? 'opacity-70' : ''}`}>
          {shownSteps.map(function renderStep(step, index) {
            return (
              <Fragment key={step.id}>
                {index > 0 ? (
                  <StepArrow label={STEP_ACTIONS[index - 1]} isFilled={!isReadOnly && shownSteps[index - 1].isSettled} />
                ) : null}
                <li className="list-none">
                  <StepCard step={step} onOpen={isReadOnly ? null : stepActions[step.id]} />
                </li>
              </Fragment>
            )
          })}
        </ol>
      </section>
    </div>
  )
}

export default FetReviewFlow
