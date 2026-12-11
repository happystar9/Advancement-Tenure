import StepParticipants from './step-participants.jsx'
import DueStamp from '../fet-forms/due-stamp.jsx'
import SeeMoreText from '../dossier/explorer/dossier-see-more.jsx'
import { CurrentStepBadge, StepCheckItem } from './step-markers.jsx'
import { STEP_TONE_CLASS, SELECTED_STEP_CLASS, INTERACTIVE_STEP_CLASS } from './review-flow-styles.js'

function toneClass(tone, isSelected) {
  if (STEP_TONE_CLASS[tone]) {
    return `${STEP_TONE_CLASS[tone]} ${isSelected ? SELECTED_STEP_CLASS : ''}`
  }

  return ''
}

function cardClass(isCurrent, isDimmed, isReadonly, isSelected, tone) {
  const colored = toneClass(tone, isSelected)

  if (colored) {
    return colored
  }

  if (isSelected) {
    return `${SELECTED_STEP_CLASS} bg-white text-badger-800`
  }

  if (isCurrent) {
    return 'border-badger-100 bg-white text-badger-800 hover:bg-badger-50'
  }

  if (isDimmed) {
    return 'border-badger-100 bg-white/70 text-gray-400 shadow-sm hover:bg-gray-50'
  }

  if (isReadonly) {
    return 'border-dashed border-badger-300 bg-white text-badger-800 hover:bg-badger-50'
  }

  return 'border-badger-100 bg-white text-badger-800 hover:bg-badger-50'
}

function withoutHover(classes) {
  return classes.split(' ').filter((name) => !name.startsWith('hover:')).join(' ')
}

function captionClass(isDimmed, captionTone) {
  if (isDimmed) {
    return 'text-gray-400'
  }

  if (captionTone === 'positive') {
    return 'text-green-700'
  }

  return 'text-gray-500'
}

function CardDues({ dues = [] }) {
  if (!dues.length) {
    return null
  }

  return (
    <ul className="mt-1.5 grid justify-items-start gap-1">
      {dues.map(function renderDue(line, index) {
        if (typeof line === 'string') {
          return (
            <li key={`${index}-${line}`} className="text-xs font-medium text-gray-600">
              {line}
            </li>
          )
        }

        return (
          <li key={`${index}-${line.label}-${line.date}`}>
            <DueStamp
              value={line.date}
              label={line.label}
              isDone={line.isDone}
              isExtended={line.isExtended}
              isOverdue={Boolean(line.isOverdue)}
              size="sm"
              as="span"
              className="inline-block"
            />
          </li>
        )
      })}
    </ul>
  )
}

// A corner button sits beside the title instead of over it, so long titles wrap rather than hide behind it.
function CardCorner({ number, cornerAction }) {
  return (
    <div className="-mt-1 flex shrink-0 items-center gap-2">
      {number ? <span className="text-xl font-bold leading-none">{number}</span> : null}
      {cornerAction}
    </div>
  )
}

function CardCopy({ title, participants, caption, detail, dues = [], actions = null, cornerAction = null, isCurrent, number, copyClass }) {
  const visibleCaption = /^(not reviewed|none yet|not started|letter|submit packet)$/i.test(String(caption ?? '').trim()) ? '' : caption

  return (
    <>
      <div className={cornerAction ? '' : 'pr-8'}>
        {isCurrent ? <CurrentStepBadge /> : null}
        {cornerAction ? (
          <div className="flex items-start justify-between gap-2">
            <p className="min-w-0 text-sm font-semibold leading-snug">{title}</p>
            <CardCorner number={number} cornerAction={cornerAction} />
          </div>
        ) : (
          <p className="text-sm font-semibold leading-snug">{title}</p>
        )}
        <StepParticipants participants={participants} />
        <CardDues dues={dues} />
        {actions ? <div className="mt-2 grid gap-2">{actions}</div> : null}
      </div>
      {number && !cornerAction ? (
        <div className="absolute top-2 right-3">
          <span className="text-xl font-bold leading-none">{number}</span>
        </div>
      ) : null}
      {visibleCaption || detail ? (
        <div className="mt-2 space-y-0.5">
          {visibleCaption ? <p className={`text-xs ${copyClass}`}>{visibleCaption}</p> : null}
          {detail ? <p className={`text-xs ${copyClass}`}>{detail}</p> : null}
        </div>
      ) : null}
    </>
  )
}

function CheckRows({ items }) {
  return items.map(function renderCheck(item) {
    return (
      <StepCheckItem key={item.id} isChecked={item.isChecked} label={item.label} />
    )
  })
}

function CardChecks({ checks, heading = '' }) {
  if (!checks.length) {
    return null
  }

  return (
    <ul className="pointer-events-none mt-2 grid gap-1" aria-label={heading || 'Step progress'}>
      {heading ? (
        <li className="text-[10px] font-semibold text-gray-500">{heading}</li>
      ) : null}
      <CheckRows items={checks} />
    </ul>
  )
}

function CardBody({
  title,
  participants,
  caption,
  detail,
  dues = [],
  actions = null,
  cornerAction = null,
  description,
  checks = [],
  checkHeading = '',
  extra = null,
  footer = null,
  isCurrent,
  number,
  copyClass,
}) {
  return (
    <>
      <CardCopy
        title={title}
        participants={participants}
        caption={caption}
        detail={detail}
        dues={dues}
        actions={actions}
        cornerAction={cornerAction}
        isCurrent={isCurrent}
        number={number}
        copyClass={copyClass}
      />
      {description ? <SeeMoreText text={description} className="mt-2" /> : null}
      {extra ? <div className="mt-2">{extra}</div> : null}
      <CardChecks checks={checks} heading={checkHeading} />
      {footer ? <div className="mt-auto pt-3">{footer}</div> : null}
    </>
  )
}

const CONTROL_SELECTOR = 'button, input, select, textarea, a, label'

// Clicks and keys inside a card's own controls stay with that control instead of opening the step.
function isInsideControl(event) {
  return Boolean(event.target.closest(CONTROL_SELECTOR))
}

function LandingCard({
  title,
  participants,
  caption = '',
  detail = '',
  dues = [],
  actions = null,
  cornerAction = null,
  description = '',
  checks = [],
  checkHeading = '',
  extra = null,
  footer = null,
  isCurrent = false,
  isDimmed = false,
  isDisabled = false,
  isReadonly = false,
  isStatic = false,
  isSelected = false,
  captionTone = 'muted',
  tone = '',
  number,
  onClick,
}) {
  const baseClass =
    'relative flex h-full min-h-[12rem] w-full flex-col justify-between rounded-2xl border-2 px-4 py-3 text-left shadow-md'
  const hasExtra =
    Boolean(description) || Boolean(actions) || Boolean(extra) || Boolean(footer) || checks.length > 0 || dues.length > 0

  const bodyProps = isDisabled
    ? { title, participants, caption, detail, dues, description, checks, checkHeading, extra, number, copyClass: 'text-gray-400' }
    : {
        title,
        participants,
        caption,
        detail,
        dues,
        actions,
        cornerAction,
        description,
        checks,
        checkHeading,
        extra,
        footer,
        isCurrent,
        number,
        copyClass: captionClass(isDimmed, captionTone),
      }

  function activate(event) {
    if (isInsideControl(event)) {
      return
    }

    onClick?.(event)
  }

  function onKeyDown(event) {
    if (isInsideControl(event)) {
      return
    }

    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      onClick?.(event)
    }
  }

  const extraClass = hasExtra ? '!justify-start' : ''
  const toneClasses = cardClass(isCurrent, isDimmed, isReadonly, isSelected, tone)
  let wrapperProps = {
    role: 'button',
    tabIndex: 0,
    'aria-pressed': isSelected,
    onClick: activate,
    onKeyDown,
    className: `${baseClass} cursor-pointer ${INTERACTIVE_STEP_CLASS} ${extraClass} ${toneClasses}`,
  }

  if (isDisabled) {
    wrapperProps = {
      'aria-disabled': 'true',
      className: `${baseClass} cursor-not-allowed border-badger-100 bg-white/70 text-gray-400 shadow-sm`,
    }
  } else if (isStatic) {
    wrapperProps = { className: `${baseClass} ${extraClass} ${withoutHover(toneClasses)}` }
  }

  return (
    <div {...wrapperProps}>
      <CardBody {...bodyProps} />
    </div>
  )
}

export default LandingCard
