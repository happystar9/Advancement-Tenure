import BlockArrow from './block-arrow.jsx'
import LandingArrow from './landing-arrow.jsx'
import LandingCard from './landing-card.jsx'
import PathReturnConnector from './path-return-connector.jsx'

const PATH_FRAME = 'mx-auto w-full max-w-[61rem]'

function columnClass(count, hasLargeArrows = false) {
  const stacked = 'grid-cols-1'

  if (count === 5) {
    return hasLargeArrows
      ? `${stacked} lg:grid-cols-[minmax(0,1fr)_4rem_minmax(0,1fr)_4rem_minmax(0,1fr)_4rem_minmax(0,1fr)_4rem_minmax(0,1fr)]`
      : `${stacked} lg:grid-cols-[minmax(0,1fr)_2.5rem_minmax(0,1fr)_2.5rem_minmax(0,1fr)_2.5rem_minmax(0,1fr)_2.5rem_minmax(0,1fr)]`
  }

  if (count === 4) {
    return `${stacked} lg:grid-cols-[minmax(0,1fr)_2.5rem_minmax(0,1fr)_2.5rem_minmax(0,1fr)_2.5rem_minmax(0,1fr)]`
  }

  return hasLargeArrows
    ? `${stacked} lg:grid-cols-[minmax(0,1fr)_4rem_minmax(0,1fr)_4rem_minmax(0,1fr)]`
    : `${stacked} lg:grid-cols-[minmax(0,1fr)_2.5rem_minmax(0,1fr)_2.5rem_minmax(0,1fr)]`
}

// Points from the selected step down to the panel it opened.
function SelectedPointer() {
  return (
    <div className="pointer-events-none absolute top-full left-1/2 z-10 mt-1 hidden -translate-x-1/2 lg:block">
      <svg viewBox="0 0 20 12" className="h-3 w-5 text-orange-500" aria-hidden="true">
        <path d="M0 0h20L10 12z" fill="currentColor" />
      </svg>
    </div>
  )
}

function PathSlot({ item, hasPointer = false }) {
  return (
    <div className="relative flex h-full w-full flex-col">
      {item.aboveInfo ? (
        <div className="absolute top-2.5 right-full z-10 mr-2 hidden lg:block">{item.aboveInfo}</div>
      ) : null}
      {item.above ? (
        <p className="pointer-events-none mb-1 text-center text-[11px] font-semibold text-badger-700 lg:absolute lg:right-0 lg:bottom-full lg:left-0">
          {item.above}
        </p>
      ) : null}
      <LandingCard
        title={item.title}
        participants={item.participants}
        caption={item.caption}
        detail={item.detail}
        dues={item.dues}
        actions={item.actions}
        cornerAction={item.cornerAction}
        description={item.description}
        checks={item.checks}
        checkHeading={item.checkHeading}
        isCurrent={item.isCurrent}
        isDimmed={item.isDimmed}
        isDisabled={item.isDisabled}
        isReadonly={item.isReadonly}
        isStatic={item.isStatic}
        isSelected={item.isSelected}
        captionTone={item.captionTone}
        tone={item.tone}
        number={item.number}
        onClick={item.onClick}
      />
      {hasPointer ? <SelectedPointer /> : null}
      {item.hasDownConnector ? (
        <div className="pointer-events-none absolute top-full left-1/2 z-10 -translate-x-1/2">
          <LandingArrow direction="down" />
        </div>
      ) : null}
    </div>
  )
}

function PathArrow({ direction, isFilled = false, isLarge = false, isDark = false }) {
  if (isLarge) {
    return (
      <span className="flex justify-center px-1 py-1 lg:h-full lg:items-center lg:py-0">
        <BlockArrow className="hidden lg:flex" isDark={isDark} />
        <BlockArrow direction="down" className="h-10 lg:hidden" isDark={isDark} />
      </span>
    )
  }

  return (
    <span className="flex justify-center px-1 py-1 lg:h-full lg:py-0">
      <span className="hidden w-full lg:flex">
        <LandingArrow direction={direction} isFilled={isFilled} isLarge={isLarge} />
      </span>
      <span className="lg:hidden">
        <LandingArrow direction="down" className={isLarge ? "h-12" : "h-8"} isFilled={isFilled} isLarge={isLarge} />
      </span>
    </span>
  )
}

function reverseLgOrderClass(index, count) {
  const classes = ['lg:order-1', 'lg:order-2', 'lg:order-3', 'lg:order-4', 'lg:order-5', 'lg:order-6', 'lg:order-7']

  return classes[count - index - 1] || ''
}

function rowNodes(row) {
  const direction = row.direction === 'left' ? 'left' : 'right'

  return row.items.flatMap(function appendItem(item, index) {
    const slot = <PathSlot key={item.id} item={item} hasPointer={row.isLastRow && item.isSelected} />

    if (index === 0) {
      return [slot]
    }

    const source = row.items[index - 1]

    return [
      <PathArrow
        key={`arrow-${item.id}`}
        direction={direction}
        isLarge={row.hasLargeArrows}
        isFilled={row.hasLargeArrows && source.tone === 'done'}
        isDark={Boolean(item.isReached)}
      />,
      slot,
    ]
  })
}

function placedRowNodes(row) {
  const nodes = rowNodes(row)

  if (row.direction !== 'left') {
    return nodes
  }

  return nodes.map(function reverseOnLarge(node, index) {
    return (
      <div key={node.key} className={`h-full min-w-0 ${reverseLgOrderClass(index, nodes.length)}`}>
        {node}
      </div>
    )
  })
}

function colStartClass(colOffset) {
  const starts = {
    1: 'lg:col-start-3',
    2: 'lg:col-start-5',
    3: 'lg:col-start-7',
  }

  return starts[colOffset] ?? ''
}

function PathRow({ row }) {
  const columns = row.columns ?? row.items.length
  const colOffset = row.colOffset ?? 0
  const nodes = placedRowNodes(row)

  if (colOffset > 0) {
    const startClass = colStartClass(colOffset)
    const [firstNode, ...rest] = nodes
    const nodesWithOffset = [
      <div key="col-offset-wrap" className={`h-full ${startClass}`}>
        {firstNode}
      </div>,
      ...rest,
    ]

    return (
      <div className={`grid items-stretch ${columnClass(columns, row.hasLargeArrows)}`}>
        {nodesWithOffset}
      </div>
    )
  }

  return (
    <div className={`grid items-stretch ${columnClass(columns, row.hasLargeArrows)}`}>{nodes}</div>
  )
}

function LandingPath({ rows, note = '', className = '', frameClass = PATH_FRAME }) {
  return (
    <div className={`${frameClass} ${className}`}>
      {note ? <p className="mb-3 text-sm text-gray-500">{note}</p> : null}
      <div>
        {rows.map(function renderRow(row, index) {
          const isJoinedToPrevious = Boolean(rows[index - 1]?.hasReturnConnector)
          const spacing = index === 0 || isJoinedToPrevious ? '' : 'mt-12'

          return (
            <div key={row.id} className={spacing}>
              <PathRow row={{ ...row, isLastRow: index === rows.length - 1 }} />
              {row.hasReturnConnector ? <PathReturnConnector isDark={Boolean(rows[index + 1]?.items[0]?.isReached)} /> : null}
            </div>
          )
        })}
      </div>
    </div>
  )
}

export { PATH_FRAME, PathArrow }
export default LandingPath
