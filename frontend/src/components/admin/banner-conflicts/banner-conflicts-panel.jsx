import { useState } from 'react'
import useBannerConflicts from '../../../hooks/admin/use-banner-conflicts.js'
import useMissingRank from '../../../hooks/admin/use-missing-rank.js'
import BannerSyncPanel from '../banner-sync-panel.jsx'
import BannerConflictChanges from './banner-conflict-changes.jsx'
import BannerConflictDepartures from './banner-conflict-departures.jsx'
import BannerConflictPeople from './banner-conflict-people.jsx'
import BannerMissingRank from './banner-missing-rank.jsx'
import { matchesPersonSearch, matchesSearch, resultMessage, splitConflicts } from '../../../lib/admin/banner-conflicts/banner-conflict-format.js'

const TAB_CLASS = 'cursor-pointer rounded-lg px-4 py-2 text-sm font-semibold'
const ACTIVE_TAB = `${TAB_CLASS} bg-badger-800 text-white`
const IDLE_TAB = `${TAB_CLASS} text-badger-700 ring-1 ring-badger-200 hover:bg-badger-50`

function Section({ title, text, children }) {
  return (
    <section className="grid gap-3">
      <div>
        <h3 className="text-lg font-semibold text-badger-800">{title}</h3>
        <p className="text-sm text-gray-600">{text}</p>
      </div>
      {children}
    </section>
  )
}

function StatusTabs({ status, summary, onChange }) {
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label="Which conflicts to show">
      <button type="button" onClick={() => onChange('open')} className={status === 'open' ? ACTIVE_TAB : IDLE_TAB}>
        Needs review ({summary?.open ?? 0})
      </button>
      <button type="button" onClick={() => onChange('ignored')} className={status === 'ignored' ? ACTIVE_TAB : IDLE_TAB}>
        Show ignored ({summary?.ignored ?? 0})
      </button>
      <button
        type="button"
        onClick={() => onChange('missing-rank')}
        className={status === 'missing-rank' ? ACTIVE_TAB : IDLE_TAB}
      >
        Missing rank info ({summary?.missingRank ?? 0})
      </button>
    </div>
  )
}

function ResultNote({ result, error }) {
  if (error) {
    return <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error.message}</p>
  }

  if (!result) {
    return null
  }

  const message = resultMessage(result)

  return (
    <div role="status" className={`rounded-lg p-3 text-sm ${message.errors.length ? 'bg-orange-50 text-orange-800' : 'bg-gray-50 text-gray-700'}`}>
      <p>{message.text}</p>
      {message.errors.length > 0 && (
        <ul className="list-disc pl-5">
          {message.errors.map((text) => <li key={text}>{text}</li>)}
        </ul>
      )}
    </div>
  )
}

function OpenSections({ conflicts, trackChoices, onResolve, isBusy }) {
  const { changes, people, departures } = splitConflicts(conflicts)

  return (
    <>
      <Section
        title={`New people from Banner (${people.length})`}
        text="People in Banner who are not in our records yet. Add brings them in with the track you pick; a track you change from Banner's is marked custom. If their email already belongs to someone here, Same person links that record to Banner and then compares its fields. Ignore keeps them out until you restore them."
      >
        <BannerConflictPeople
          conflicts={people}
          mode="review"
          trackChoices={trackChoices}
          onResolve={onResolve}
          isBusy={isBusy}
        />
      </Section>

      <Section
        title={`Field and office changes (${changes.length})`}
        text="Banner has a different value than our records. Use Banner to take it, or keep ours to mark the field custom. A kept value is not flagged again until Banner sends something new."
      >
        <BannerConflictChanges conflicts={changes} trackChoices={trackChoices} onResolve={onResolve} isBusy={isBusy} />
      </Section>

      <Section
        title={`Left or returned (${departures.length})`}
        text="Faculty Banner stopped sending, or who are back after being marked as left. Mark as left stops their login, keeps them off FET teams, and stops their emails. Still here and Keep as left are not asked again until Banner changes."
      >
        <BannerConflictDepartures conflicts={departures} onResolve={onResolve} isBusy={isBusy} />
      </Section>
    </>
  )
}

function MissingRankSection({ search, trackChoices }) {
  const { people, save } = useMissingRank()
  const shown = (people.data?.people ?? []).filter((person) => matchesPersonSearch(person, search))

  if (people.isPending) {
    return <p className="text-sm text-gray-500">Loading faculty missing rank info...</p>
  }

  if (people.isError) {
    return <p role="alert" className="text-sm text-red-700">{people.error.message}</p>
  }

  return (
    <Section
      title={`Missing rank info (${shown.length})`}
      text="Tenured and tenure-track faculty, chairs, and deans with no rank or no rank start date, usually because Banner sends none. The Banner job title is a hint. Whatever you change here is marked custom so Banner pulls leave it alone."
    >
      {save.isError && <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{save.error.message}</p>}
      <BannerMissingRank
        people={shown}
        rankChoices={people.data.rankChoices}
        trackChoices={trackChoices}
        onSave={(facultyId, rank, rankStartedOn) => save.mutate({ facultyId, rank, rankStartedOn })}
        isBusy={save.isPending}
      />
    </Section>
  )
}

function BannerConflictsPanel() {
  const [status, setStatus] = useState('open')
  const [search, setSearch] = useState('')
  const isMissingRank = status === 'missing-rank'
  const { conflicts, resolve } = useBannerConflicts(status === 'ignored' ? 'ignored' : 'open')
  const shown = (conflicts.data?.conflicts ?? []).filter((conflict) => matchesSearch(conflict, search))
  const trackChoices = conflicts.data?.trackChoices ?? []

  function handleResolve(ids, choice, onDone, tracks) {
    resolve.mutate({ ids, choice, tracks }, { onSuccess: () => onDone?.() })
  }

  function changeStatus(next) {
    resolve.reset()
    setStatus(next)
  }

  return (
    <div className="grid gap-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 className="text-2xl font-semibold text-badger-800">Banner Conflicts</h2>
          <p className="text-sm text-gray-600">Nothing from Banner changes our records until you decide here.</p>
        </div>
        <BannerSyncPanel />
      </div>

      <StatusTabs status={status} summary={conflicts.data?.summary} onChange={changeStatus} />

      <label className="grid max-w-sm gap-1 text-sm font-medium text-gray-700">
        Search by name, email, department, or Banner ID
        <input
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          className="rounded-lg border border-gray-300 p-2 font-normal"
        />
      </label>

      {isMissingRank && <MissingRankSection search={search} trackChoices={trackChoices} />}

      {!isMissingRank && <ResultNote result={resolve.data} error={resolve.error} />}

      {!isMissingRank && conflicts.isPending && <p className="text-sm text-gray-500">Loading Banner conflicts...</p>}
      {!isMissingRank && conflicts.isError && (
        <p role="alert" className="text-sm text-red-700">{conflicts.error.message}</p>
      )}

      {conflicts.data && status === 'open' && (
        <OpenSections conflicts={shown} trackChoices={trackChoices} onResolve={handleResolve} isBusy={resolve.isPending} />
      )}

      {conflicts.data && status === 'ignored' && (
        <Section title={`Ignored people (${shown.length})`} text="Banner people you chose to leave out. Restore puts them back in review.">
          <BannerConflictPeople conflicts={shown} mode="ignored" onResolve={handleResolve} isBusy={resolve.isPending} />
        </Section>
      )}
    </div>
  )
}

export default BannerConflictsPanel
