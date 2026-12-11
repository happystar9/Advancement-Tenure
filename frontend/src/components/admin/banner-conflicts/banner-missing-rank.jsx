import { useState } from 'react'
import { PRIMARY_BUTTON, formatDate } from '../../../lib/admin/banner-conflicts/banner-conflict-format.js'
import TrackPicker from './track-picker.jsx'
import { todayIso } from '../../../lib/format-date.js'

const FIELD_CLASS = 'rounded-lg border border-gray-300 p-1.5 text-sm'

// A rank the Banner job title starts with, e.g. "Associate Professor, Dean". The longest
// match wins so "Associate Professor" is not read as "Professor".
function suggestedRank(jobTitle, rankChoices) {
  const title = (jobTitle || '').toLowerCase()
  const matches = rankChoices.filter((rank) => title.startsWith(rank.toLowerCase()))

  return matches.sort((first, second) => second.length - first.length)[0] ?? ''
}

function personDetails(person) {
  const parts = [person.department, person.tenureStatus || 'No tenure status', ...person.offices]

  return parts.filter(Boolean).join(' | ')
}

// The saved rank when it is one of the choices, otherwise a guess from the Banner job title.
function startingRank(person, rankChoices) {
  return rankChoices.includes(person.rank) ? person.rank : suggestedRank(person.bannerJobTitle, rankChoices)
}

function RankNote({ savedRank }) {
  if (!savedRank) {
    return <p className="text-sm text-orange-800">No rank on record.</p>
  }

  return <p className="text-sm text-gray-700">Rank on record: {savedRank}</p>
}

function StartDateNote({ savedDate }) {
  if (!savedDate) {
    return <p className="text-sm text-orange-800">No rank start date on record.</p>
  }

  return <p className="text-sm text-gray-700">Rank start date on record: {formatDate(savedDate)}</p>
}

function JobTitle({ title }) {
  if (!title) {
    return <p className="text-sm text-gray-500">Banner sends no primary job title.</p>
  }

  return (
    <p className="text-sm text-gray-700">
      Banner job title: <span className="font-semibold text-badger-800">{title}</span>
    </p>
  )
}

function MissingRankRow({ person, rankChoices, trackChoices, onSave, isBusy }) {
  const [rank, setRank] = useState(() => startingRank(person, rankChoices))
  const [startDate, setStartDate] = useState(person.rankStartedOn)

  return (
    <li className="flex flex-wrap items-start justify-between gap-3 rounded-xl border border-badger-100 bg-white p-3">
      <div className="grid gap-0.5">
        <p className="font-semibold text-badger-800">{person.personName}</p>
        <p className="text-sm text-gray-600">{person.email} | Banner ID {person.bannerId}</p>
        <p className="text-xs text-gray-500">{personDetails(person)}</p>
        <JobTitle title={person.bannerJobTitle} />
        <RankNote savedRank={person.rank} />
        <StartDateNote savedDate={person.rankStartedOn} />
        <TrackPicker
          facultyId={person.facultyId}
          personName={person.personName}
          currentTrack={person.tenureStatus}
          trackChoices={trackChoices}
        />
      </div>
      <div className="flex flex-wrap items-end gap-2">
        <label className="grid gap-1 text-xs font-medium text-gray-700">
          Rank
          <select
            value={rank}
            onChange={(event) => setRank(event.target.value)}
            className={`${FIELD_CLASS} cursor-pointer font-normal`}
          >
            <option value="">Choose a rank</option>
            {rankChoices.map((choice) => <option key={choice} value={choice}>{choice}</option>)}
          </select>
        </label>
        <label className="grid gap-1 text-xs font-medium text-gray-700">
          Rank start date
          <input
            type="date"
            value={startDate}
            max={todayIso()}
            onChange={(event) => setStartDate(event.target.value)}
            className={`${FIELD_CLASS} cursor-pointer font-normal`}
          />
        </label>
        <button
          type="button"
          disabled={!rank || !startDate || isBusy}
          onClick={() => onSave(person.facultyId, rank, startDate)}
          className={PRIMARY_BUTTON}
        >
          Save rank
        </button>
      </div>
    </li>
  )
}

function BannerMissingRank({ people, rankChoices, trackChoices, onSave, isBusy }) {
  if (people.length === 0) {
    return <p className="text-sm text-gray-500">Everyone we review has a rank and rank start date.</p>
  }

  return (
    <ul className="grid gap-2">
      {people.map((person) => (
        <MissingRankRow
          key={person.facultyId}
          person={person}
          rankChoices={rankChoices}
          trackChoices={trackChoices}
          onSave={onSave}
          isBusy={isBusy}
        />
      ))}
    </ul>
  )
}

export default BannerMissingRank
