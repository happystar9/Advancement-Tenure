import { useState } from 'react'
import { CurrentStepBadge } from '../landing/step-markers.jsx'
import { STEP_TONE_CLASS } from '../landing/review-flow-styles.js'
import ForwardConfirmDialog from '../atc/forward-confirm-dialog.jsx'

const CARD_CLASS = 'relative flex h-full min-h-[10rem] w-full flex-col rounded-2xl border-2 px-4 py-3 text-left'
const FORWARD_BUTTON =
  'flex w-fit cursor-pointer items-center gap-2 rounded-lg border border-badger-200 bg-badger-50 px-3 py-2 text-xs font-semibold text-badger-800 hover:bg-badger-100 disabled:cursor-not-allowed disabled:border-gray-200 disabled:bg-gray-100 disabled:text-gray-500'

function cardTone(step) {
  if (step.isCurrent) {
    return 'border-badger-800 bg-white text-badger-800 shadow-lg'
  }

  if (step.isDone) {
    return `${STEP_TONE_CLASS.done} shadow-sm`
  }

  return 'border-gray-200 bg-gray-50 text-gray-600'
}

function statusTone(step) {
  if (step.isCurrent) {
    return 'text-amber-700'
  }

  if (step.isDone) {
    return step.isNegative ? 'text-red-700' : 'text-green-700'
  }

  return 'text-gray-500'
}

function PersonIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4 shrink-0" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="7" r="3" />
      <path d="M5 21v-2a7 7 0 0 1 14 0v2" />
    </svg>
  )
}

function StatusIcon({ isDone, isNegative }) {
  if (isDone && isNegative) {
    return (
      <svg viewBox="0 0 16 16" className="h-4 w-4 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
        <path d="M4.5 4.5l7 7M11.5 4.5l-7 7" />
      </svg>
    )
  }

  if (isDone) {
    return (
      <svg viewBox="0 0 16 16" className="h-4 w-4 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M3.5 8.5l3 3 6-6.5" />
      </svg>
    )
  }

  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4 shrink-0" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 2" />
    </svg>
  )
}

function ArrowRightIcon() {
  return (
    <svg viewBox="0 0 16 16" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M3 8h10M9 4l4 4-4 4" />
    </svg>
  )
}

function ForwardAction({ step, forward }) {
  const [pendingChoice, setPendingChoice] = useState(null)
  const isReady = step.isCurrent && step.canForward && !forward.isBusy

  return (
    <div className="mt-3 grid gap-2">
      <button type="button" disabled={!isReady} onClick={() => setPendingChoice(true)} className={FORWARD_BUTTON}>
        Recommend and forward to Provost
        <ArrowRightIcon />
      </button>
      <button type="button" disabled={!isReady} onClick={() => setPendingChoice(false)} className={FORWARD_BUTTON}>
        Don&rsquo;t recommend and forward to Provost
        <ArrowRightIcon />
      </button>
      {step.canForward ? null : (
        <p className="text-[11px] text-gray-500">Available once the FET sends a complete packet to A&amp;T</p>
      )}
      {pendingChoice !== null ? (
        <ForwardConfirmDialog isRecommended={pendingChoice} packet={forward} onClose={() => setPendingChoice(null)} />
      ) : null}
    </div>
  )
}

// Admins forward from the step card itself; everyone else sees where the packet is.
function hasForwardButton(step, forward) {
  return Boolean(step.isForward && forward && !step.isDone)
}

function AdminStepCard({ step, forward }) {
  const showsButton = hasForwardButton(step, forward)

  return (
    <div className={`${CARD_CLASS} ${cardTone(step)}`} aria-current={step.isCurrent ? 'step' : undefined}>
      <div className="pr-8">
        {step.isCurrent ? <CurrentStepBadge /> : null}
        <p className="text-sm font-semibold leading-snug">{step.title}</p>
      </div>
      <span className="absolute top-3 right-4 text-xl font-bold leading-none">{step.number}</span>
      <p className="mt-2 flex items-center gap-2 text-xs">
        <PersonIcon />
        <span><span className="sr-only">Who: </span>{step.participant}</span>
      </p>
      {showsButton ? null : (
        <p className={`mt-2 flex items-start gap-2 text-xs font-medium ${statusTone(step)}`}>
          <StatusIcon isDone={step.isDone} isNegative={step.isNegative} />
          <span>{step.status}</span>
        </p>
      )}
      {showsButton ? <ForwardAction step={step} forward={forward} /> : null}
    </div>
  )
}

export { ArrowRightIcon, CARD_CLASS, PersonIcon, StatusIcon }
export default AdminStepCard
