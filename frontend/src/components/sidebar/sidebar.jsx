import { useState } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'

import { fetSidebarLabel } from '../../lib/fet-forms/shared/form-review-helpers.js'
import useAssignedReviews from '../../hooks/fet-forms/page/use-assigned-reviews.js'
import useDossier from '../../hooks/dossier/use-dossier.js'
import useAuthMe from '../../hooks/login/use-auth-me.js'
import useSwitchRole from '../../hooks/login/use-switch-role.js'
import useViewer from '../../hooks/login/use-viewer.js'
import useFacultyPerson from '../../hooks/people/use-faculty-person.js'
import { requestMasquerade } from '../../hooks/masquerade/use-masquerade-event.js'
import useMasquerade from '../../hooks/use-masquerade.js'
import useToast from '../../hooks/use-toast.js'
import FacultyPhoto from '../faculty-photo.jsx'
import Masquerade from '../masquerade.jsx'
import masqueradeTabRoles from '../../lib/sidebar/masquerade-tab-roles.js'
import { ITEM_CLASS, highestRole, isFetRole, labelWithRole, menuTabs, sidebarTabs } from '../../lib/sidebar/sidebar-helpers.js'
import roleText from '../../lib/sidebar/role-text.js'
import SidebarIcon from './sidebar-icon.jsx'
import SidebarNav from './sidebar-nav.jsx'
import SidebarToggle from './sidebar-toggle.jsx'
import { removeMasqueradeSession } from '../../lib/masquerade/masquerade-session.js'

const SIDEBAR_COLLAPSED_KEY = 'sidebar-collapsed'

function readSidebarCollapsed() {
  return localStorage.getItem(SIDEBAR_COLLAPSED_KEY) === 'true'
}

function writeSidebarCollapsed(isCollapsed) {
  localStorage.setItem(SIDEBAR_COLLAPSED_KEY, String(isCollapsed))
}

function rankText(rank) {
  return String(rank ?? '').trim()
}

function placementText(session, person) {
  if (session.roleName === 'admin' || !session.facultyId) {
    return ''
  }

  return [person?.division, person?.department].filter(Boolean).join(' · ')
}

function MasqueradeBanner({ session, label, person, isSidebarCollapsed, onReturn }) {
  if (!session) {
    return null
  }

  const placement = placementText(session, person)
  const leftPadding = isSidebarCollapsed ? 'pl-14' : 'pl-6'

  return (
    <div className={`flex flex-wrap items-center justify-between gap-3 bg-orange-500 py-3 pr-6 text-badger-900 ${leftPadding}`}>
      <p className="text-sm font-medium">
        Masquerading as <strong>{label}</strong>
        {placement ? <span className="ml-2 opacity-80">{placement}</span> : null}
      </p>
      <div className="flex items-center gap-2">
        <Masquerade onChoose={requestMasquerade} isCompact />
        <button
          type="button"
          onClick={onReturn}
          className="cursor-pointer rounded-lg bg-badger-800 px-3 py-1.5 text-xs font-semibold text-white uppercase"
        >
          Return to Admin
        </button>
      </div>
    </div>
  )
}

function SidebarFooter({ onLogout }) {
  return (
    <div className="mt-auto border-t border-white/15 px-3 py-4">
      <ul className="grid gap-1">
        <li>
          <Link
            to="/notification-settings"
            className={`${ITEM_CLASS} cursor-pointer text-white hover:bg-white/5 hover:text-orange-400`}
          >
            <SidebarIcon name="mail" />
            Email Notifications
          </Link>
        </li>
        <li>
          <button
            type="button"
            onClick={onLogout}
            className={`${ITEM_CLASS} cursor-pointer text-white hover:bg-white/5 hover:text-orange-400`}
          >
            <SidebarIcon name="logout" />
            Logout
          </button>
        </li>
      </ul>
    </div>
  )
}

function Sidebar({ role, children }) {
  const me = useAuthMe()
  const { pathname } = useLocation()
  const [searchParams] = useSearchParams()
  const switchRole = useSwitchRole()
  const showToast = useToast()
  const viewerFromSession = useViewer()
  const { masqueradeSession, returnToAdmin } = useMasquerade()
  const facultyId = viewerFromSession.facultyId
  const staffId = viewerFromSession.staffId
  const viewer = { facultyId, staffId }
  const activeRole = me.data?.activeRole || role || ''
  const [isCollapsed, setIsCollapsed] = useState(readSidebarCollapsed)

  const allowedRoles = me.data?.allowedRoles ?? []
  const tabRoles = masqueradeSession
    ? masqueradeTabRoles(activeRole, masqueradeSession.roleNames)
    : (allowedRoles.length ? allowedRoles : [activeRole])
  const isDossierPage = activeRole === 'faculty_member' || pathname === '/facultylandingpage'
  const showsFetTabs = tabRoles.some((name) => isFetRole(name))
  const assigned = useAssignedReviews(showsFetTabs ? facultyId : null)
  const masqueradePerson = useFacultyPerson(masqueradeSession?.facultyId)
  const currentPerson = masqueradeSession ? masqueradePerson.data : me.data
  const personRoles = masqueradeSession
    ? [masqueradeSession.roleName, ...(masqueradeSession.roleNames ?? []), currentPerson?.officeName, facultyId ? 'faculty_member' : '']
    : allowedRoles
  // On a FET page the person is acting as that team's lead or member, so the label names that role.
  const displayRole = isFetRole(activeRole) ? activeRole : highestRole([...personRoles, activeRole])
  const masqueradeLabel = masqueradeSession ? labelWithRole(masqueradeSession.label, displayRole) : ''
  const currentUserName = masqueradeLabel
    || [currentPerson?.firstName, currentPerson?.lastName].filter(Boolean).join(' ')
    || assigned.viewer?.name
    || 'Current User'
  const currentRank = rankText(currentPerson?.rank)
  const photoFacultyId = masqueradeSession ? masqueradeSession.facultyId : me.data?.facultyId
  const photoPerson = useFacultyPerson(photoFacultyId)
  const reviewId = viewerFromSession.reviewId
  const selectedReviewId = reviewId || (assigned.teams[0] ? String(assigned.teams[0].reviewId) : '')
  const dossier = useDossier(isDossierPage ? facultyId : null)

  const tabs = menuTabs(sidebarTabs({
    roleNames: tabRoles,
    teams: assigned.teams,
    viewer,
    labelForTeam: fetSidebarLabel,
    officeName: currentPerson?.officeName,
  }), {
    isDossierPage,
    categories: dossier.categories,
  })

  function openItem(item) {
    switchRole(item.roleName, item.to, {
      reviewId: item.reviewId ?? null,
      dossierId: item.dossierId ?? null,
    }).catch((error) => {
      showToast(error?.message || 'Could not switch role', 'error')
    })
  }

  function handleLogout() {
    removeMasqueradeSession()
    window.location.assign('/api/auth/logout')
  }

  function setCollapsed(nextCollapsed) {
    setIsCollapsed(nextCollapsed)
    writeSidebarCollapsed(nextCollapsed)
  }

  function collapseSidebar() {
    setCollapsed(true)
  }

  function toggleCollapsed() {
    setCollapsed(!isCollapsed)
  }

  return (
    <div className="min-h-svh bg-gray-50 text-gray-800">
      <aside
        className={`fixed left-0 top-0 z-50 flex h-svh w-80 flex-col overflow-hidden bg-badger-700 transition-all duration-200 ${isCollapsed ? '-translate-x-full' : 'translate-x-0'}`}
      >
        <button
          type="button"
          onClick={collapseSidebar}
          className="absolute top-4 right-3 z-[60] flex h-7 w-7 cursor-pointer items-center justify-center text-white/70 transition-colors hover:text-white"
          aria-label="Collapse sidebar"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="h-5 w-5"
            aria-hidden="true"
          >
            <path d="m15 6-6 6 6 6" />
          </svg>
        </button>
        <div className="flex gap-3 px-5 pt-5 pb-4">
          {photoFacultyId ? (
            <FacultyPhoto
              photoUrl={photoPerson.data?.photoUrl}
              name={currentUserName}
              sizeClass="w-16 self-start"
            />
          ) : null}
          <div className="min-w-0 pr-6">
            <p className="text-sm font-semibold text-white">{currentUserName}</p>
            <p className="mt-1 text-xs text-white/60">
              Your Role is <span className="text-white">{roleText(displayRole, 'User')}</span>
            </p>
            {currentRank ? (
              <p className="mt-1 text-xs text-white/60">
                Your Rank is <span className="text-white">{currentRank}</span>
              </p>
            ) : null}
          </div>
        </div>
        <SidebarNav
          items={tabs}
          isOnFetPage={isFetRole(activeRole)}
          selectedReviewId={selectedReviewId}
          searchParams={searchParams}
          onOpenItem={openItem}
        />
        <SidebarFooter onLogout={handleLogout} />
      </aside>
      <SidebarToggle isCollapsed={isCollapsed} onToggle={toggleCollapsed} />
      <main className={`transition-all duration-200 ${isCollapsed ? 'pl-0' : 'pl-80'}`}>
        <MasqueradeBanner
          session={masqueradeSession}
          label={masqueradeLabel}
          person={masqueradePerson.data}
          isSidebarCollapsed={isCollapsed}
          onReturn={returnToAdmin}
        />
        {children}
      </main>
    </div>
  )
}

export default Sidebar
