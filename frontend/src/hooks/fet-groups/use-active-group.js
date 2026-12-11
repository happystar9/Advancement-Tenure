import { useEffect, useRef, useState } from 'react'
import { groupAnchorId, scrollToGroup } from '../../lib/table/fet-groups.js'

const ACTIVE_LINE_PX = 160
const BOTTOM_SLACK_PX = 4
const USER_SCROLL_EVENTS = ['wheel', 'touchstart', 'keydown', 'mousedown']

function isAtPageBottom() {
  const page = document.scrollingElement ?? document.documentElement

  return page.scrollTop + window.innerHeight >= page.scrollHeight - BOTTOM_SLACK_PX
}

function groupInView(groupIds) {
  if (isAtPageBottom()) {
    return groupIds[groupIds.length - 1]
  }

  let activeId = groupIds[0]

  for (const id of groupIds) {
    const node = document.getElementById(groupAnchorId(id))

    if (node && node.getBoundingClientRect().top <= ACTIVE_LINE_PX) {
      activeId = id
    }
  }

  return activeId
}

function useActiveGroup(groupIds, isReady) {
  const [activeId, setActiveId] = useState('')
  const clickedId = useRef('')
  const idsKey = groupIds.join('|')

  useEffect(() => {
    const ids = idsKey ? idsKey.split('|') : []

    if (!isReady || ids.length === 0) {
      return undefined
    }

    let frame = 0

    function updateActive() {
      frame = 0

      if (!clickedId.current) {
        setActiveId(groupInView(ids))
      }
    }

    function scheduleUpdate() {
      if (!frame) {
        frame = window.requestAnimationFrame(updateActive)
      }
    }

    function releaseClick() {
      clickedId.current = ''
    }

    scheduleUpdate()
    window.addEventListener('scroll', scheduleUpdate, { passive: true })
    window.addEventListener('resize', scheduleUpdate)
    USER_SCROLL_EVENTS.forEach((name) => window.addEventListener(name, releaseClick, { passive: true }))

    return () => {
      window.cancelAnimationFrame(frame)
      window.removeEventListener('scroll', scheduleUpdate)
      window.removeEventListener('resize', scheduleUpdate)
      USER_SCROLL_EVENTS.forEach((name) => window.removeEventListener(name, releaseClick))
    }
  }, [idsKey, isReady])

  function jumpToGroup(id) {
    clickedId.current = id
    setActiveId(id)
    scrollToGroup(id)
  }

  return { activeId, jumpToGroup }
}

export default useActiveGroup
