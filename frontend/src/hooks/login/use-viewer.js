import useAuthMe from './use-auth-me.js'

function idText(value) {
  if (value == null || value === '') {
    return ''
  }

  return String(value)
}

function useViewer() {
  const me = useAuthMe()

  return {
    roleName: me.data?.activeRole || '',
    facultyId: idText(me.data?.activeFacultyId ?? me.data?.facultyId),
    staffId: idText(me.data?.activeStaffId ?? me.data?.staffId),
    reviewId: idText(me.data?.activeReviewId),
    dossierId: idText(me.data?.activeDossierId),
  }
}

export default useViewer
