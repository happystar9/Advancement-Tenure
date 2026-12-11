import { useState } from 'react'
import { ROLE_LABELS } from '../../../lib/admin/review-access/access-labels.js'
import MemberAccessForm from './member-access-form.jsx'

function roleDetail(member) {
  return ROLE_LABELS[member.roleName] || member.roleName
}

function AccessGrantForm({ review, grant, onDone, onCancel }) {
  const [months, setMonths] = useState('6')
  const monthsNumber = Number(months)
  const isThisReview = grant.variables?.reviewId === review.reviewId
  const isMonthsValid = Number.isInteger(monthsNumber) && monthsNumber >= 1 && monthsNumber <= 24
  const openMemberIds = review.members.filter((member) => member.isOpen).map((member) => member.memberId)

  function submit(memberIds) {
    grant.mutate(
      { reviewId: review.reviewId, memberIds, months: monthsNumber },
      { onSuccess: onDone },
    )
  }

  return (
    <MemberAccessForm
      legend="Who has access"
      members={review.members}
      defaultChecked={openMemberIds}
      memberDetail={roleDetail}
      note="Checked people get that many months starting today. Unchecked people on this team lose access."
      submitLabel="Grant access"
      pendingLabel="Granting access..."
      isSubmitting={grant.isPending && isThisReview}
      isBusy={grant.isPending}
      isSubmitDisabled={!isMonthsValid}
      errorMessage={grant.isError && isThisReview ? grant.error.message : ''}
      onSubmit={submit}
      onCancel={onCancel}
    >
      <label className="grid w-40 gap-2 text-sm font-medium text-gray-800">
        Months of access
        <input
          required
          type="number"
          min={1}
          max={24}
          value={months}
          onChange={(event) => setMonths(event.target.value)}
          className="rounded-lg border border-gray-300 p-2"
        />
      </label>
    </MemberAccessForm>
  )
}

export default AccessGrantForm
