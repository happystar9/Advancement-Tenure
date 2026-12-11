import { useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'

const CLOSE_DELAY_MS = 150
const PANEL_GAP_PX = 8
const VIEWPORT_PADDING_PX = 8
const DEFAULT_PANEL_HEIGHT_PX = 320
const MIN_PANEL_HEIGHT_PX = 64

function renderInfo(info) {
  if (!info) {
    return null
  }

  if (typeof info === 'function') {
    const InfoContent = info

    return <InfoContent />
  }

  return info
}

function InfoLegend({ items, className = '' }) {
  return (
    <ul className={`grid gap-2 ${className}`}>
      {items.map(function renderItem(item) {
        return (
          <li key={item.id} className="flex items-center gap-3">
            <span
              aria-hidden="true"
              className={`flex h-6 w-10 shrink-0 items-center justify-center rounded-lg ${item.swatch || ''}`}
            >
              {item.sample || ''}
            </span>
            <span className="text-xs text-gray-600">{item.detail}</span>
          </li>
        )
      })}
    </ul>
  )
}

function InfoPanelBody({ title, text, legend, info }) {
  const hasTitle = Boolean(title)
  const hasText = Boolean(text)
  const hasLegend = legend.length > 0

  return (
    <>
      {hasTitle ? <p className="text-xs font-semibold text-badger-800">{title}</p> : null}
      {hasText ? (
        <p className={`whitespace-pre-line text-xs text-gray-600 ${hasTitle ? 'mt-2' : ''}`}>{text}</p>
      ) : null}
      {hasLegend ? <InfoLegend items={legend} className={hasTitle || hasText ? 'mt-2' : ''} /> : null}
      {info ? (
        <div className={hasTitle || hasText || hasLegend ? 'mt-2' : ''}>{renderInfo(info)}</div>
      ) : null}
    </>
  )
}

function readPanelPosition(button, opensRight, panel) {
  const rect = button.getBoundingClientRect()
  const viewportHeight = window.innerHeight
  const spaceBelow = viewportHeight - rect.bottom - PANEL_GAP_PX - VIEWPORT_PADDING_PX
  const spaceAbove = rect.top - PANEL_GAP_PX - VIEWPORT_PADDING_PX
  const panelHeight = panel
    ? Math.max(panel.scrollHeight, panel.getBoundingClientRect().height)
    : DEFAULT_PANEL_HEIGHT_PX
  const opensUp = panelHeight > spaceBelow && spaceAbove > spaceBelow
  const availableHeight = Math.max(opensUp ? spaceAbove : spaceBelow, MIN_PANEL_HEIGHT_PX)

  return {
    top: opensUp ? 'auto' : rect.bottom + PANEL_GAP_PX,
    bottom: opensUp ? viewportHeight - rect.top + PANEL_GAP_PX : 'auto',
    left: opensRight ? rect.left : rect.right,
    maxHeight: availableHeight,
    opensRight,
    opensUp,
    bridgeTop: opensUp ? rect.top - PANEL_GAP_PX : rect.bottom,
    bridgeLeft: rect.left,
    bridgeWidth: rect.width,
  }
}

function clearCloseTimer(closeTimerRef) {
  if (closeTimerRef.current === null) {
    return
  }

  window.clearTimeout(closeTimerRef.current)
  closeTimerRef.current = null
}

function InfoHoverPanel({
  panelRef,
  position,
  panelClassName,
  title,
  text,
  legend,
  info,
  onMouseEnter,
  onMouseLeave,
}) {
  if (!position) {
    return null
  }

  return createPortal(
    <>
      <div
        className="fixed z-[80]"
        style={{
          top: position.bridgeTop,
          left: position.bridgeLeft,
          width: position.bridgeWidth,
          height: PANEL_GAP_PX,
        }}
        onMouseEnter={onMouseEnter}
        onMouseLeave={onMouseLeave}
      />
      <div
        ref={panelRef}
        className={`fixed z-[80] overflow-y-auto rounded-2xl border border-badger-100 bg-white p-3 shadow-md ${panelClassName || 'w-72'}`}
        style={{
          top: position.top,
          bottom: position.bottom,
          left: position.left,
          maxHeight: position.maxHeight,
          transform: position.opensRight ? undefined : 'translateX(-100%)',
        }}
        onMouseEnter={onMouseEnter}
        onMouseLeave={onMouseLeave}
      >
        <InfoPanelBody title={title} text={text} legend={legend} info={info} />
      </div>
    </>,
    document.body,
  )
}

function InfoButton({
  label = 'More information',
  title = '',
  text = '',
  legend = [],
  panelClassName = '',
  buttonClassName = 'border-badger-200 bg-white text-badger-700 hover:bg-badger-50',
  opensRight = false,
  variant = 'icon',
  children = null,
}) {
  const buttonRef = useRef(null)
  const panelRef = useRef(null)
  const closeTimerRef = useRef(null)
  const [isOpen, setIsOpen] = useState(false)
  const [position, setPosition] = useState(null)

  function openPanel() {
    const button = buttonRef.current

    clearCloseTimer(closeTimerRef)

    if (!button) {
      return
    }

    setPosition(readPanelPosition(button, opensRight, panelRef.current))
    setIsOpen(true)
  }

  function scheduleClose() {
    clearCloseTimer(closeTimerRef)
    closeTimerRef.current = window.setTimeout(function closePanel() {
      setIsOpen(false)
    }, CLOSE_DELAY_MS)
  }

  useLayoutEffect(
    function watchPosition() {
      if (!isOpen) {
        return undefined
      }

      function placePanel() {
        const button = buttonRef.current

        if (!button) {
          return
        }

        setPosition(readPanelPosition(button, opensRight, panelRef.current))
      }

      placePanel()
      window.addEventListener('scroll', placePanel, true)
      window.addEventListener('resize', placePanel)

      return function stopWatching() {
        window.removeEventListener('scroll', placePanel, true)
        window.removeEventListener('resize', placePanel)
        clearCloseTimer(closeTimerRef)
      }
    },
    [isOpen, opensRight],
  )

  const isLink = variant === 'link'
  const controlClass = isLink
    ? 'mt-1 cursor-pointer text-sm font-medium text-badger-700 underline decoration-badger-300 underline-offset-2 hover:text-badger-800'
    : `flex h-7 w-7 cursor-pointer items-center justify-center rounded-full border text-xs font-semibold shadow-sm ${buttonClassName}`

  return (
    <div className="relative shrink-0">
      <button
        ref={buttonRef}
        type="button"
        aria-label={isLink ? undefined : label}
        onMouseEnter={openPanel}
        onMouseLeave={scheduleClose}
        onFocus={openPanel}
        onBlur={scheduleClose}
        className={controlClass}
      >
        {isLink ? label : 'i'}
      </button>

      {isOpen ? (
        <InfoHoverPanel
          panelRef={panelRef}
          position={position}
          panelClassName={panelClassName}
          title={title}
          text={text}
          legend={legend}
          info={children}
          onMouseEnter={openPanel}
          onMouseLeave={scheduleClose}
        />
      ) : null}
    </div>
  )
}

function InfoRow({
  className = '',
  label = 'More information',
  title = '',
  text = '',
  legend = [],
  panelClassName = '',
  info = null,
  children,
}) {
  return (
    <div className={`flex items-center gap-3 ${className}`}>
      <div className="min-w-0 flex-1">{children}</div>
      <InfoButton
        label={label}
        title={title}
        text={text}
        legend={legend}
        panelClassName={panelClassName}
      >
        {info}
      </InfoButton>
    </div>
  )
}

export { InfoRow }
export default InfoButton
