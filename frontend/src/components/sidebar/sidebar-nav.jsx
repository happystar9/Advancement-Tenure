import { useState } from 'react'
import { NavLink } from 'react-router-dom'

import { isItemActive, tabClassName } from '../../lib/sidebar/sidebar-helpers.js'
import SidebarIcon from './sidebar-icon.jsx'

function SidebarChevron({ isOpen }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={`h-4 w-4 transition-transform ${isOpen ? 'rotate-90' : ''}`}
      aria-hidden="true"
    >
      <path d="m9 6 6 6-6 6" />
    </svg>
  )
}

function SidebarNavItem({
  item,
  isOnFetPage,
  selectedReviewId,
  searchParams,
  onOpenItem,
}) {
  const hasChildren = item.children?.length > 0

  if (item.isGroup) {
    return (
      <SidebarGroup
        item={item}
        isOnFetPage={isOnFetPage}
        selectedReviewId={selectedReviewId}
        searchParams={searchParams}
        onOpenItem={onOpenItem}
      />
    )
  }

  return (
    <li>
      <NavLink
        to={item.to}
        onClick={(event) => {
          if (!onOpenItem || !item.roleName) {
            return
          }

          event.preventDefault()
          onOpenItem(item)
        }}
        className={({ isActive }) =>
          tabClassName({
            isActive: isItemActive(item, isActive, isOnFetPage, selectedReviewId, searchParams),
          })
        }
      >
        {item.icon ? <SidebarIcon name={item.icon} /> : null}
        {item.label}
      </NavLink>
      {hasChildren ? (
        <ul className="mt-1 grid gap-1 pl-6">
          {item.children.map((child) => (
            <SidebarNavItem
              key={child.id}
              item={child}
              isOnFetPage={isOnFetPage}
              selectedReviewId={selectedReviewId}
              searchParams={searchParams}
              onOpenItem={onOpenItem}
            />
          ))}
        </ul>
      ) : null}
    </li>
  )
}

function groupHasView(item, view) {
  return Boolean(view) && item.children.some((child) => child.search?.view === view)
}

function SidebarGroup({ item, isOnFetPage, selectedReviewId, searchParams, onOpenItem }) {
  const view = searchParams.get('view')
  const isCurrentGroup = groupHasView(item, view)
  const [isOpen, setIsOpen] = useState(isCurrentGroup)
  const [lastView, setLastView] = useState(view)

  if (view !== lastView) {
    setLastView(view)
    if (isCurrentGroup) {
      setIsOpen(true)
    }
  }

  return (
    <li>
      <button
        type="button"
        aria-expanded={isOpen}
        onClick={() => setIsOpen((open) => !open)}
        className="flex w-full cursor-pointer items-center justify-between rounded-lg px-3 pt-3 pb-1 text-xs font-semibold tracking-wide text-white/50 uppercase hover:text-orange-400"
      >
        {item.label}
        <SidebarChevron isOpen={isOpen} />
      </button>
      {isOpen ? (
        <ul className="mt-1 grid gap-1 pl-4">
          {item.children.map((child) => (
            <SidebarNavItem
              key={child.id}
              item={child}
              isOnFetPage={isOnFetPage}
              selectedReviewId={selectedReviewId}
              searchParams={searchParams}
              onOpenItem={onOpenItem}
            />
          ))}
        </ul>
      ) : null}
    </li>
  )
}

function SidebarNav({
  items,
  isOnFetPage,
  selectedReviewId,
  searchParams,
  onOpenItem,
}) {
  return (
    <nav className="flex-1 overflow-y-auto px-3 pt-2">
      <ul className="grid gap-1">
        {items.map((item) => (
          <SidebarNavItem
            key={item.id}
            item={item}
            isOnFetPage={isOnFetPage}
            selectedReviewId={selectedReviewId}
            searchParams={searchParams}
            onOpenItem={onOpenItem}
          />
        ))}
      </ul>
    </nav>
  )
}

export default SidebarNav
