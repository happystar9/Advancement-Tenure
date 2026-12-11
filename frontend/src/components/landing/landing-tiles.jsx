import LandingCard from './landing-card.jsx'

function gridClass(columns) {
  if (columns === 1) {
    return 'grid-cols-1'
  }

  if (columns === 2) {
    return 'sm:grid-cols-2'
  }

  if (columns === 4) {
    return 'sm:grid-cols-2 xl:grid-cols-4'
  }

  return 'grid-cols-3'
}

function LandingTiles({ items, columns = 3, className = '' }) {
  return (
    <div className={`grid gap-4 ${gridClass(columns)} ${className}`}>
      {items.map(function renderItem(item) {
        return (
          <LandingCard
            key={item.id}
            title={item.title}
            caption={item.caption}
            detail={item.detail}
            description={item.description}
            isCurrent={item.isCurrent}
            isDimmed={item.isDimmed}
            isDisabled={item.isDisabled}
            isReadonly={item.isReadonly}
            isSelected={item.isSelected}
            captionTone={item.captionTone}
            tone={item.tone}
            onClick={item.onClick}
          />
        )
      })}
    </div>
  )
}

export default LandingTiles
