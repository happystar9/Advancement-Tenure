import { reviewLabel } from '../../lib/dossier/review-label.js'
import PersonCombobox from '../person-combobox/person-combobox.jsx'
import { departmentHeading, divisionHeading, sortByDivision } from '../../lib/fet-create/faculty-groups.js'
import { FET_TRACKS, isAdvancementTrack } from '../../lib/fet-create/fet-review-track.js'
import FetTargetRank from './fet-target-rank.jsx'
import InfoButton from '../info-button.jsx'

const FIELD =
  'rounded-lg border border-badger-200 bg-white px-2.5 py-1.5 text-sm text-gray-800 outline-none focus:border-orange-500'
const INLINE_LABEL = 'text-xs font-semibold text-gray-500'
const DUE_DATE_INFO =
  'The date the final FET packet is due. The semester it falls in sets the dossier, letter, and response due dates. It defaults to the last day of the coming spring semester and can be changed.'

function ReviewTypeField({ form }) {
  if (!form.isTrackChoice) {
    return (
      <span className="rounded-lg bg-badger-50 px-2.5 py-1.5 text-sm text-gray-700 ring-1 ring-badger-100">
        {reviewLabel(form.reviewType)}
      </span>
    )
  }

  const isTopRank = form.advancement.status === 'top'

  return (
    <select
      id="fet-review-type"
      className={`${FIELD} cursor-pointer`}
      value={form.track}
      onChange={(event) => form.setTrack(event.target.value)}
    >
      {FET_TRACKS.map((option) => (
        <option key={option} value={option} disabled={isTopRank && isAdvancementTrack(option)}>
          {option}
        </option>
      ))}
    </select>
  )
}

function FetCandidateHeader({ form, facultyOptions }) {
  const candidate = form.candidate
  const subline = [candidate?.department, candidate?.rank].filter(Boolean).join(' · ')
  const options = form.isEditing ? [candidate] : sortByDivision(facultyOptions)

  return (
    <div className="grid gap-2">
      <label htmlFor="fet-create-faculty-search" className="text-sm font-semibold text-badger-800">
        Faculty member under review
      </label>
      <PersonCombobox
        options={options}
        valueId={form.isEditing ? candidate.id : form.selectedFacultyId}
        onChange={form.selectFaculty}
        isDisabled={form.isEditing}
        groupFor={divisionHeading}
        subgroupFor={departmentHeading}
      />

      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
        <p className="text-xs text-gray-500">{subline}</p>
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <label htmlFor="fet-review-type" className="flex items-center gap-2">
            <span className={INLINE_LABEL}>Review</span>
            <ReviewTypeField form={form} />
            <FetTargetRank reviewType={form.reviewType} advancement={form.advancement} />
          </label>
          <div className="flex items-center gap-2">
            <label htmlFor="fet-due-date" className="flex items-center gap-2">
              <span className={INLINE_LABEL}>Packet due</span>
              <input
                id="fet-due-date"
                type="date"
                required
                aria-invalid={!form.dueDate}
                className={`${FIELD} cursor-pointer ${form.dueDate ? '' : 'border-red-400 bg-red-50'}`}
                value={form.dueDate}
                onChange={(event) => form.setDueDate(event.target.value)}
              />
            </label>
            <InfoButton label="What is the packet due date?" title="FET packet due date" text={DUE_DATE_INFO} />
          </div>
        </div>
      </div>

      {form.needsOptIn ? (
        <p role="status" className="text-sm text-amber-800">
          This faculty member must opt in to rank advancement from their dossier before an advancement review can start.
        </p>
      ) : null}
    </div>
  )
}

export default FetCandidateHeader
