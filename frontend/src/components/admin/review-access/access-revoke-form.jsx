import MemberAccessForm from './member-access-form.jsx'

function emailDetail(member) {
  return member.email
}

function AccessRevokeForm({ review, revoke, onDone, onCancel }) {
  const openMembers = review.members.filter((member) => member.isOpen)
  const isThisReview = revoke.variables?.reviewId === review.reviewId

  function submit(memberIds) {
    revoke.mutate({ reviewId: review.reviewId, memberIds }, { onSuccess: onDone })
  }

  return (
    <MemberAccessForm
      tone="danger"
      legend="Who loses access"
      members={openMembers}
      memberDetail={emailDetail}
      note="Checked people lose access now, in the app and in SharePoint. Everyone else keeps their dates."
      submitLabel="Revoke access"
      pendingLabel="Revoking access..."
      isSubmitting={revoke.isPending && isThisReview}
      isBusy={revoke.isPending}
      errorMessage={revoke.isError && isThisReview ? revoke.error.message : ''}
      onSubmit={submit}
      onCancel={onCancel}
    />
  )
}

export default AccessRevokeForm
