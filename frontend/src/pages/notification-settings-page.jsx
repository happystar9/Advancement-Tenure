import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import useMyEmailPreference from '../hooks/email-settings/use-my-email-preference.js'

const CARD_CLASS = 'grid gap-4 rounded-2xl bg-white p-6 ring-1 ring-badger-200'
const OPTIONS = [
  { value: 'immediate', label: 'Right away', text: 'Each notification arrives within a few minutes of what happened.' },
  { value: 'summary', label: 'In my daily summary', text: 'Notifications wait for your summary email each weekday morning.' },
]

function DeliveryOption({ option, isChecked, isDisabled, onChoose }) {
  const ring = isChecked ? 'ring-2 ring-badger-700 bg-badger-50' : 'ring-1 ring-badger-200 hover:bg-badger-50'

  return (
    <label className={`flex cursor-pointer items-start gap-3 rounded-xl p-4 ${ring}`}>
      <input
        type="radio"
        name="delivery"
        value={option.value}
        checked={isChecked}
        disabled={isDisabled}
        onChange={() => onChoose(option.value)}
        className="mt-1 cursor-pointer accent-badger-700"
      />
      <span>
        <span className="block text-sm font-semibold text-badger-800">{option.label}</span>
        <span className="block text-sm text-gray-600">{option.text}</span>
      </span>
    </label>
  )
}

function SaveStatus({ save }) {
  if (save.isPending) {
    return <p role="status" className="text-sm text-gray-600">Saving...</p>
  }

  if (save.isError) {
    return <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{save.error.message}</p>
  }

  if (save.isSuccess) {
    return <p role="status" className="text-sm font-medium text-green-700">Saved.</p>
  }

  return null
}

function NotificationSettingsPage() {
  const { preference, save } = useMyEmailPreference()
  const data = preference.data

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <header className="grid gap-1">
        <h1 className="text-2xl font-semibold text-badger-800">Email Notifications</h1>
        {data?.email ? <p className="text-sm text-gray-600">Emails go to {data.email}.</p> : null}
      </header>
      {preference.isError ? (
        <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{preference.error.message}</p>
      ) : null}
      <section className={CARD_CLASS} aria-labelledby="notification-emails-title">
        <div>
          <h2 id="notification-emails-title" className="text-lg font-semibold text-badger-800">Notification emails</h2>
          <p className="text-sm text-gray-600">
            These tell you something happened on a review you are part of, like a letter being shared with you or a
            response coming in.
          </p>
        </div>
        <fieldset className="grid gap-3" disabled={!data}>
          <legend className="sr-only">How you get notification emails</legend>
          {OPTIONS.map((option) => (
            <DeliveryOption
              key={option.value}
              option={option}
              isChecked={data?.delivery === option.value}
              isDisabled={save.isPending}
              onChoose={(value) => save.mutate(value)}
            />
          ))}
        </fieldset>
        <SaveStatus save={save} />
      </section>
      <section className={CARD_CLASS} aria-labelledby="reminder-emails-title">
        <h2 id="reminder-emails-title" className="text-lg font-semibold text-badger-800">Reminder emails</h2>
        <p className="text-sm text-gray-600">
          Reminders about due dates always come in your daily summary, sent weekday mornings, and only on days you
          have something new. Notifications cannot be turned off, but you can move them into the summary above.
        </p>
      </section>
    </div>
  )
}

export default NotificationSettingsPage
