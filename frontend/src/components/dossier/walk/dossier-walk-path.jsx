import { formatDate } from '../../../lib/format-date.js'
import LandingPath from '../../landing/landing-path.jsx'
import LandingTiles from '../../landing/landing-tiles.jsx'
import { isEnabledGroup } from '../../../lib/dossier/dossier-walk-groups.js'

function dueCaption(dueDate) {
  if (!dueDate) {
    return ''
  }

  const label = formatDate(dueDate, { empty: '' })

  if (!label) {
    return ''
  }

  return `Due by ${label}`
}

function toItem(group, onSelectGroup, isSelected, tone, dueDate) {
  const isReadonly = group.kind === 'readonly'
  const isIdle = tone === 'idle'

  return {
    id: group.id,
    title: group.label,
    caption: dueCaption(dueDate),
    description: group.description || '',
    isCurrent: false,
    isSelected,
    isDimmed: isIdle || Boolean(group.isDimmed),
    isDisabled: !isEnabledGroup(group),
    isReadonly,
    tone: isIdle ? '' : tone,
    above: tone === 'action' ? 'Current step' : '',
    onClick: function selectGroup() {
      onSelectGroup(group.id)
    },
  }
}

function DossierWalkPath({
  groups,
  onSelectGroup,
  hasArrows = false,
  selectedId = null,
  columns = 3,
  className = '',
  tones = {},
  dues = {},
}) {
  const items = groups.map(function mapGroup(group) {
    const isSelected = group.id === selectedId

    return toItem(group, onSelectGroup, isSelected, tones[group.id] || '', dues[group.id])
  })

  if (hasArrows) {
    return (
      <div className={`mt-6 ${className}`}>
        <LandingPath frameClass="w-full" rows={[{ id: 'home', items }]} />
      </div>
    )
  }

  return (
    <div className={className || 'mt-6'}>
      <LandingTiles columns={columns} items={items} />
    </div>
  )
}

export default DossierWalkPath
