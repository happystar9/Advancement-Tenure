import { useState } from 'react'
import { RowCardItem } from './row-card.jsx'
import ExpandChevron from './table/expand-chevron.jsx'

function groupHasSelection(children, selectedId) {
  return children.some(function matchChild(child) {
    return child.id === selectedId
  })
}

function isRowSelected(item, selectedId, isOpen, isGroupOpen) {
  const hasChildren = Boolean(item.children?.length)
  const childIsSelected = hasChildren && groupHasSelection(item.children, selectedId)

  if (hasChildren) {
    return isOpen || childIsSelected
  }

  return item.id === selectedId && !isGroupOpen
}

function SelectorPill({ item, isSelected, onSelect }) {
  return (
    <ul className="grid gap-2">
      <RowCardItem
        label={item.label}
        caption={item.caption || ''}
        captionTone={item.captionTone || 'muted'}
        isSelected={isSelected}
        surfaceClass={item.surfaceClass || ''}
        info={item.info || null}
        onClick={function selectItem() {
          onSelect(item.id)
        }}
      />
    </ul>
  )
}

function SelectorGroup({ item, isOpen, isSelected, onToggle, selectedId, onSelect }) {
  return (
    <div className="grid gap-2">
      <ul className="grid gap-2">
        <RowCardItem
          label={item.label}
          caption={item.caption || ''}
          captionTone={item.captionTone || 'muted'}
          isSelected={isSelected}
          surfaceClass={isSelected ? 'bg-badger-50' : item.surfaceClass || ''}
          leading={<ExpandChevron isOpen={isOpen} />}
          info={item.info || null}
          onClick={onToggle}
        />
      </ul>
      {isOpen ? (
        <ul className="grid gap-2 pl-4">
          {item.children.map(function renderChild(child) {
            return (
              <RowCardItem
                key={child.id}
                label={child.label}
                caption={child.caption || ''}
                captionTone={child.captionTone || 'muted'}
                isSelected={child.id === selectedId}
                surfaceClass={child.surfaceClass || ''}
                info={child.info || null}
                onClick={function selectChild() {
                  onSelect(child.id)
                }}
              />
            )
          })}
        </ul>
      ) : null}
    </div>
  )
}

function SelectorRows({ items, selectedId, onSelect }) {
  const [openIds, setOpenIds] = useState(function startOpen() {
    return items
      .filter(function selectedGroup(item) {
        return item.children?.length && groupHasSelection(item.children, selectedId)
      })
      .map(function groupId(item) {
        return item.id
      })
  })

  function toggleGroup(groupId) {
    setOpenIds(function nextOpen(current) {
      if (current.includes(groupId)) {
        return current.filter(function keep(id) {
          return id !== groupId
        })
      }

      return [...current, groupId]
    })
  }

  function chooseTopItem(id) {
    setOpenIds([])
    onSelect(id)
  }

  return (
    <div className="grid gap-2">
      {items.map(function renderItem(item) {
        const isOpen = openIds.includes(item.id)
        const isGroupOpen = openIds.length > 0

        if (item.children?.length) {
          return (
            <SelectorGroup
              key={item.id}
              item={item}
              isOpen={isOpen}
              isSelected={isRowSelected(item, selectedId, isOpen, isGroupOpen)}
              onToggle={function toggle() {
                toggleGroup(item.id)
              }}
              selectedId={selectedId}
              onSelect={onSelect}
            />
          )
        }

        return (
          <SelectorPill
            key={item.id}
            item={item}
            isSelected={isRowSelected(item, selectedId, false, isGroupOpen)}
            onSelect={chooseTopItem}
          />
        )
      })}
    </div>
  )
}

export default SelectorRows
