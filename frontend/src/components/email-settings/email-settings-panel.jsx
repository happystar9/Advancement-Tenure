import { useState } from 'react'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../button-styles.js'
import useEmailSettings from '../../hooks/email-settings/use-email-settings.js'
import { changedValues, defaultText, draftFrom, groupSettings } from '../../lib/email-settings/email-settings.js'

const INPUT_CLASS = 'w-full rounded-lg border border-badger-200 bg-white px-3 py-2 text-sm text-badger-800 focus:border-orange-500 focus:outline-none'

function SendingStatus({ isEnabled }) {
  return isEnabled ? (
    <p className="rounded-lg bg-green-50 px-3 py-2 text-sm font-medium text-green-800 ring-1 ring-green-200">
      Email sending is on for this server.
    </p>
  ) : (
    <p className="rounded-lg bg-orange-50 px-3 py-2 text-sm font-medium text-orange-800 ring-1 ring-orange-200">
      Email sending is off for this server. Emails are recorded as skipped and never sent later.
    </p>
  )
}

function SettingRow({ setting, value, onChange }) {
  const id = `email-setting-${setting.key}`

  return (
    <div className="grid gap-2 border-t border-badger-100 py-4 sm:grid-cols-[minmax(0,3fr)_minmax(0,2fr)] sm:gap-6">
      <div>
        <label htmlFor={id} className="text-sm font-semibold text-badger-800">{setting.label}</label>
        <p className="text-sm text-gray-600">{setting.help}</p>
      </div>
      <div className="grid gap-1">
        <input
          id={id}
          type={setting.kind === 'time' ? 'time' : 'text'}
          value={value}
          placeholder={setting.kind === 'month_day' ? 'Not set' : ''}
          onChange={(event) => onChange(setting.key, event.target.value)}
          className={INPUT_CLASS}
        />
        <p className="text-xs text-gray-500">{defaultText(setting)}</p>
      </div>
    </div>
  )
}

function EmailSettingsForm({ settings, save }) {
  const [draft, setDraft] = useState(() => draftFrom(settings))
  const changed = changedValues(settings, draft)
  const hasChanges = Object.keys(changed).length > 0

  function update(key, value) {
    setDraft((current) => ({ ...current, [key]: value }))
  }

  function submit(event) {
    event.preventDefault()
    save.mutate(changed)
  }

  return (
    <form onSubmit={submit} className="grid gap-6">
      {groupSettings(settings).map((group) => (
        <section key={group.name} className="rounded-2xl bg-white px-6 pt-5 pb-1 ring-1 ring-badger-200">
          <h3 className="pb-2 text-lg font-semibold text-badger-800">{group.name}</h3>
          {group.settings.map((setting) => (
            <SettingRow key={setting.key} setting={setting} value={draft[setting.key] ?? ''} onChange={update} />
          ))}
        </section>
      ))}
      <div className="flex flex-wrap items-center gap-3">
        <button type="submit" disabled={!hasChanges || save.isPending} className={PRIMARY_BUTTON}>
          {save.isPending ? 'Saving...' : 'Save changes'}
        </button>
        <button type="button" disabled={!hasChanges || save.isPending} onClick={() => setDraft(draftFrom(settings))} className={SECONDARY_BUTTON}>
          Undo changes
        </button>
        {save.isError ? <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{save.error.message}</p> : null}
        {save.isSuccess && !hasChanges ? <p role="status" className="text-sm font-medium text-green-700">Saved.</p> : null}
      </div>
    </form>
  )
}

function EmailSettingsPanel() {
  const { settings, save } = useEmailSettings()
  const data = settings.data

  return (
    <div className="grid gap-6">
      <div className="grid gap-2">
        <h2 className="text-2xl font-semibold text-badger-800">Email Settings</h2>
        <p className="text-sm text-gray-600">
          Dates and timing for review emails. Changes take effect at the next morning&apos;s run, and nothing already
          sent goes out again.
        </p>
        {data ? <SendingStatus isEnabled={data.isSendingEnabled} /> : null}
      </div>
      {settings.isError ? <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{settings.error.message}</p> : null}
      {settings.isPending ? <p className="text-sm text-gray-600">Loading settings...</p> : null}
      {data ? <EmailSettingsForm key={JSON.stringify(draftFrom(data.settings))} settings={data.settings} save={save} /> : null}
    </div>
  )
}

export default EmailSettingsPanel
