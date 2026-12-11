function idText(value) {
  if (value == null || value === '') {
    return ''
  }

  return String(value)
}

function sameActing(me, acting) {
  if (!me || !acting?.roleName) {
    return false
  }

  return me.activeRole === acting.roleName
    && idText(me.activeFacultyId) === idText(acting.facultyId)
    && idText(me.activeStaffId) === idText(acting.staffId)
    && idText(me.activeReviewId) === idText(acting.reviewId)
    && idText(me.activeDossierId) === idText(acting.dossierId)
}

// A history entry from an earlier masquerade names someone else; replaying it would switch back to them.
function isSessionPerson(session, acting) {
  if (!session || !acting) {
    return false
  }

  return idText(session.facultyId) === idText(acting.facultyId)
    && idText(session.staffId) === idText(acting.staffId)
}

function applyActing(queryClient, acting) {
  queryClient.setQueryData(['auth-me'], (current) => {
    if (!current) {
      return current
    }

    return {
      ...current,
      activeRole: acting.roleName,
      activeFacultyId: acting.facultyId,
      activeStaffId: acting.staffId,
      activeReviewId: acting.reviewId,
      activeDossierId: acting.dossierId,
    }
  })
}

function masqueradePath(node) {
  if (node.roleName === 'faculty_member' && node.facultyId) {
    return '/facultylandingpage'
  }

  return '/home'
}

export { applyActing, isSessionPerson, masqueradePath, sameActing }
