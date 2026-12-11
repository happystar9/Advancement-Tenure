import { useState } from 'react'
import useFacultyRecord from '../../../hooks/admin/use-faculty-record.js'
import { ROUNDED_BOX, ROUNDED_TABLE, RecordTable, RecordValue } from './faculty-record-cell.jsx'
import RevertBannerDialog from '../revert-banner-dialog.jsx'
import useTenureClockPreview from '../../../hooks/admin/use-tenure-clock-preview.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'

const HEAD_CLASS =
  'sticky top-0 z-10 border border-badger-200 bg-badger-50 px-3 py-1.5 text-left text-xs font-semibold uppercase tracking-wide text-badger-700 shadow-[inset_0_-1px_0_var(--color-badger-200)]'
const CELL_CLASS = 'border border-badger-200 px-3 py-1.5 text-sm text-gray-800'

const RANK_ROWS = [
  { key: 'rankInstructor', label: 'Instructor' },
  { key: 'rankAssistant', label: 'Assistant' },
  { key: 'rankAssociate', label: 'Associate' },
  { key: 'rankProfessor', label: 'Professor' },
]

const TENURE_ROWS = [
  { key: 'tenureEligible', label: 'Eligible for tenure' },
  { key: 'tenureReduction', label: 'Reduction in tenure' },
  { key: 'interimReview', label: 'Interim review' },
  { key: 'tenureReview', label: 'Tenure review' },
  { key: 'tenureAwarded', label: 'Tenure awarded' },
  { key: 'leaveStart', endKey: 'leaveEnd', label: 'Leave of absence' },
  { key: 'sabbaticalStart', endKey: 'sabbaticalEnd', label: 'Sabbatical' },
  { key: 'retiredOn', label: 'Retire/Left' },
]

const NOTE_PREFIX = 'note:'
const MILESTONE_WORDS = /interim|advancement|tenure/i

const HEADER_FIELDS = [
  { key: 'division', label: 'Division' },
  { key: 'department', label: 'Department' },
  { key: 'hired', label: 'Start date' },
  { key: 'track', label: 'Track' },
  { key: 'rank', label: 'Rank' },
  { key: 'rankStartedOn', label: 'Rank start date' },
  { key: 'terminalDegree', label: 'Terminal degree' },
]

const CLOCK_KEYS = ['hired', 'track', 'tenureReduction', 'tenureEligible']

// Interim and Tenure review semesters come from the backend for the values being shown.
function withReviewTerms(rows, terms) {
  const texts = { interimReview: terms?.interimReview ?? '', tenureReview: terms?.tenureReview ?? '' }

  return rows.map((row) => (row.key in texts ? { ...row, text: texts[row.key] } : row))
}

// Eligibility and reduction are linked: whichever was edited last decides the other.
function derivedClockKey(changedKey) {
  if (!changedKey) {
    return null
  }

  return changedKey === 'tenureEligible' ? 'tenureReduction' : 'tenureEligible'
}

function linkedDraft(draft, changedKey, preview) {
  const derived = derivedClockKey(changedKey)

  if (!draft || !derived || !preview) {
    return draft
  }

  return { ...draft, [derived]: preview[derived] ?? draft[derived] }
}

function yearsFrom(record) {
  return Object.keys(record)
    .filter((key) => key.startsWith(NOTE_PREFIX))
    .map((key) => key.slice(NOTE_PREFIX.length))
    .sort()
}

function changedFields(record, draft) {
  return Object.fromEntries(
    Object.entries(draft).filter(([key, value]) => value !== (record[key] ?? '')),
  )
}

function SheetActions({ isEditing, isSaving, onEdit, onCancel, onSave }) {
  if (!isEditing) {
    return <button type="button" onClick={onEdit} className={SECONDARY_BUTTON}>Edit record</button>
  }

  return (
    <div className="flex gap-2">
      <button type="button" disabled={isSaving} onClick={onSave} className={PRIMARY_BUTTON}>
        {isSaving ? 'Saving...' : 'Save changes'}
      </button>
      <button type="button" disabled={isSaving} onClick={onCancel} className={SECONDARY_BUTTON}>Cancel</button>
    </div>
  )
}

function SheetHeader({ cellProps }) {
  return (
    <dl className="grid gap-x-6 gap-y-2 sm:grid-cols-2 lg:grid-cols-3">
      {HEADER_FIELDS.map((item) => (
        <div key={item.key}>
          <dt className="text-xs font-semibold uppercase tracking-wide text-gray-500">{item.label}</dt>
          <dd className="mt-0.5 text-sm font-semibold text-badger-800">
            <RecordValue fieldKey={item.key} label={item.label} {...cellProps} />
          </dd>
        </div>
      ))}
    </dl>
  )
}

function YearNotes({ cellProps }) {
  const { record, draft, isEditing } = cellProps

  return (
    <div className={ROUNDED_BOX}>
      <table className={ROUNDED_TABLE}>
        <thead>
          <tr>
            <th scope="col" className={`${HEAD_CLASS} w-32`}>Year</th>
            <th scope="col" className={HEAD_CLASS}>Notes</th>
          </tr>
        </thead>
        <tbody>
          {yearsFrom(record).map((year) => {
            const key = `${NOTE_PREFIX}${year}`
            const isMilestone = MILESTONE_WORDS.test((isEditing ? draft[key] : record[key]) ?? '')

            return (
              <tr key={year} className={isMilestone ? 'bg-yellow-100' : ''}>
                <th scope="row" className={`${CELL_CLASS} text-left font-medium`}>{year}</th>
                <td className={CELL_CLASS}>
                  <RecordValue fieldKey={key} label={`Notes for ${year}`} {...cellProps} />
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function FacultyRecordSheet({ facultyId, facultyName, viewer, nameExtra = null }) {
  const { record, save, revert } = useFacultyRecord(facultyId, viewer)
  const [draft, setDraft] = useState(null)
  const [clockKey, setClockKey] = useState(null)
  const [revertTarget, setRevertTarget] = useState(null)
  const preview = useTenureClockPreview(facultyId, draft, clockKey, viewer)
  const shownDraft = linkedDraft(draft, clockKey, preview)
  const isEditing = draft !== null

  if (record.isPending) {
    return <p className="text-sm text-gray-500">Loading tenure record...</p>
  }

  if (record.isError) {
    return <p role="alert" className="text-sm text-red-700">{record.error.message}</p>
  }

  function changeField(key, value) {
    if (!CLOCK_KEYS.includes(key)) {
      setDraft((current) => ({ ...current, [key]: value }))

      return
    }

    setDraft({ ...shownDraft, [key]: value })
    setClockKey(key)
  }

  function startEditing() {
    setClockKey(null)
    setDraft({ ...values })
  }

  function stopEditing() {
    setClockKey(null)
    setDraft(null)
  }

  const values = record.data.values

  // The backend works out whichever clock field was not edited last.
  function saveDraft() {
    const fields = changedFields(values, shownDraft)
    const derived = derivedClockKey(clockKey)

    if (derived) {
      delete fields[derived]
    }

    if (Object.keys(fields).length === 0) {
      stopEditing()

      return
    }

    save.mutate(fields, { onSuccess: stopEditing })
  }

  const cellProps = {
    record: values,
    draft: shownDraft ?? {},
    isEditing,
    reductionChoices: record.data.reductionChoices,
    onChange: changeField,
    customFields: record.data.customFields,
    bannerValues: record.data.bannerValues,
    choices: record.data.choices,
    onRevert: (fieldKey, label) => {
      revert.reset()
      setRevertTarget({ fieldKey, label })
    },
    isReverting: revert.isPending,
  }

  return (
    <section className="grid gap-5 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-badger-100">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
            <h2 className="text-lg font-semibold text-badger-800">{facultyName}</h2>
            {nameExtra}
          </div>
          <p className="text-xs text-gray-500">
            Filled from faculty and review records. Editing division, department, start date, track, rank, rank start date,
            or tenure awarded changes the faculty record and marks it custom so Banner pulls leave it alone. Terminal degree is
            set here only and drives the Associate to Professor clock (16 semesters with, 20 without).
            The tenure clock starts at the first fall on or after the start date. Eligible for tenure is that year plus 6
            minus any reduction; changing either one updates the other. The FET reviews Interim in the 4th semester and
            Tenure in the 10th, and each year of reduction moves both two semesters earlier.
          </p>
        </div>
        <SheetActions
          isEditing={isEditing}
          isSaving={save.isPending}
          onEdit={startEditing}
          onCancel={stopEditing}
          onSave={saveDraft}
        />
      </div>

      {save.isError ? <p role="alert" className="text-sm text-red-700">{save.error.message}</p> : null}

      <SheetHeader cellProps={cellProps} />

      <div className="grid gap-5 lg:grid-cols-3">
        <div className={`${ROUNDED_BOX} self-start`}>
          <h3 className={`${HEAD_CLASS} border-x-0 border-t-0`}>Education</h3>
          <div className={`${CELL_CLASS} min-h-24 border-0`}>
            <RecordValue fieldKey="education" label="Education" isMultiline {...cellProps} />
          </div>
        </div>
        <RecordTable caption="Rank history" rows={RANK_ROWS} {...cellProps} />
        <RecordTable caption="Tenure history" rows={withReviewTerms(TENURE_ROWS, isEditing && preview ? preview : record.data.reviewTerms)} {...cellProps} />
      </div>

      <YearNotes cellProps={cellProps} />

      {revertTarget ? (
        <RevertBannerDialog
          target={revertTarget}
          currentValue={values[revertTarget.fieldKey]}
          bannerValue={record.data.bannerValues?.[revertTarget.fieldKey]}
          revert={revert}
          onClose={() => setRevertTarget(null)}
        />
      ) : null}
    </section>
  )
}

export default FacultyRecordSheet
