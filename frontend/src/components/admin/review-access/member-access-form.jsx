import { useState } from 'react'
import Spinner from '../../spinner.jsx'
import { DANGER_BUTTON, PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'

const TONES = {
  primary: { form: 'bg-gray-50', button: PRIMARY_BUTTON },
  danger: { form: 'bg-red-50', button: DANGER_BUTTON },
}

function MemberAccessForm({
  tone = 'primary',
  legend,
  members,
  defaultChecked = [],
  memberDetail,
  note,
  submitLabel,
  pendingLabel,
  isSubmitting,
  isBusy,
  isSubmitDisabled = false,
  errorMessage = '',
  onSubmit,
  onCancel,
  children,
}) {
  const [memberIds, setMemberIds] = useState(defaultChecked)
  const toneClasses = TONES[tone] ?? TONES.primary

  function toggle(memberId) {
    setMemberIds((current) => (
      current.includes(memberId)
        ? current.filter((id) => id !== memberId)
        : [...current, memberId]
    ))
  }

  function submit(event) {
    event.preventDefault()
    onSubmit(memberIds)
  }

  return (
    <form className={`grid gap-3 rounded-lg p-4 ${toneClasses.form}`} onSubmit={submit}>
      <fieldset className="grid gap-2">
        <legend className="text-sm font-medium text-gray-800">{legend}</legend>
        {members.map((member) => (
          <label key={member.memberId} className="flex cursor-pointer items-center gap-2 text-sm">
            <input
              type="checkbox"
              className="cursor-pointer"
              checked={memberIds.includes(member.memberId)}
              onChange={() => toggle(member.memberId)}
            />
            <span>{member.name}</span>
            <span className="text-gray-500">{memberDetail(member)}</span>
          </label>
        ))}
      </fieldset>

      {children}

      <p className="text-sm text-gray-600">{note}</p>

      <div className="flex flex-wrap items-center gap-3">
        <button
          type="submit"
          disabled={memberIds.length === 0 || isSubmitDisabled || isBusy}
          className={`inline-flex items-center gap-2 ${toneClasses.button}`}
        >
          <Spinner isActive={isSubmitting} />
          {isSubmitting ? pendingLabel : submitLabel}
        </button>
        <button type="button" onClick={onCancel} className={SECONDARY_BUTTON}>Cancel</button>
        {errorMessage && <p role="alert" className="text-sm text-red-700">{errorMessage}</p>}
      </div>
    </form>
  )
}

export default MemberAccessForm
