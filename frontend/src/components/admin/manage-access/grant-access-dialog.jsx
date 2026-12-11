import { useMemo, useState } from 'react'
import ConfirmDialog from '../../confirm-dialog.jsx'
import PersonCombobox from '../../person-combobox/person-combobox.jsx'
import { departmentHeading, divisionHeading, sortByDivision } from '../../../lib/fet-create/faculty-groups.js'
import { useAccessCandidates, useAccessPlaces } from '../../../hooks/admin/use-access.js'
import useAsyncAction from '../../../hooks/use-async-action.js'
import {
  ACCESS_ROLE_OPTIONS,
  EMPTY_NEW_STAFF,
  PLACE_KINDS,
  accessRoleLabel,
  bannerPlaces,
  isNewStaffComplete,
  isOfficeRole,
} from '../../../lib/admin/manage-access/access-roles.js'
import NewStaffFields from './new-staff-fields.jsx'

const FIELD_CLASS = 'mt-1 w-full cursor-pointer rounded-lg border border-badger-200 bg-white px-2.5 py-1.5 text-sm text-gray-800'
const LABEL_CLASS = 'mt-3 block text-sm font-medium text-badger-700'

function PlacePicker({ role, places, place, onChange }) {
  const kind = PLACE_KINDS[role]
  const options = places.data?.[kind.key] ?? []

  return (
    <label className={LABEL_CLASS}>
      {kind.noun === 'department' ? 'Department' : 'Division'}
      <select value={place} onChange={(event) => onChange(event.target.value)} className={FIELD_CLASS}>
        <option value="">Pick a {kind.noun}</option>
        {options.map((name) => <option key={name} value={name}>{name}</option>)}
      </select>
    </label>
  )
}

function bannerValueFor(person, role) {
  return role === 'department_chair' ? person.bannerChair : person.bannerDean
}

function BannerNote({ person, role, place }) {
  const bannerValue = bannerValueFor(person, role)
  const label = accessRoleLabel(role)

  if (bannerValue === null || bannerValue === undefined) {
    return <p className="mt-3 text-sm text-gray-600">Banner has not been pulled for {person.name} yet.</p>
  }

  if (bannerPlaces(bannerValue).includes(place)) {
    return <p className="mt-3 text-sm text-green-800">Matches Banner.</p>
  }

  const listed = bannerValue ? `${label} of ${bannerValue}` : `not a ${label.toLowerCase()}`

  return (
    <div role="status" className="mt-3 rounded-lg bg-orange-50 px-3 py-2 text-sm text-orange-800">
      <p className="font-semibold">This differs from Banner.</p>
      <p>
        Banner lists {person.name} as {listed}. Banner pulls will leave your choice alone, and this page
        will flag it until it matches Banner.
      </p>
    </div>
  )
}

function DeanNote({ role, place }) {
  if (role !== 'division_dean' || !place) {
    return null
  }

  return <p className="mt-3 text-sm text-gray-600">A division has one dean. If {place} has a dean now, their term ends.</p>
}

function PersonSourceToggle({ isNew, onChange }) {
  const choices = [
    { label: 'Someone in the app', isNewChoice: false },
    { label: 'New staff member', isNewChoice: true },
  ]

  return (
    <div role="radiogroup" aria-label="Who to grant" className="mt-3 inline-flex rounded-lg ring-1 ring-badger-200">
      {choices.map((choice) => (
        <button
          key={choice.label}
          type="button"
          role="radio"
          aria-checked={isNew === choice.isNewChoice}
          onClick={() => onChange(choice.isNewChoice)}
          className={`cursor-pointer px-3 py-1.5 text-sm first:rounded-l-lg last:rounded-r-lg ${
            isNew === choice.isNewChoice ? 'bg-badger-800 font-semibold text-white' : 'text-badger-700'
          }`}
        >
          {choice.label}
        </button>
      ))}
    </div>
  )
}

function ExistingPersonPicker({ candidates, options, pickedId, onChange, isDisabled }) {
  const picked = options.find((person) => person.id === pickedId) ?? null

  return (
    <>
      <label htmlFor="grant-access-person" className={LABEL_CLASS}>
        Person
      </label>
      {candidates.isError ? (
        <p className="mt-1 text-sm text-red-700">{candidates.error?.message}</p>
      ) : (
        <PersonCombobox
          inputId="grant-access-person"
          options={options}
          valueId={pickedId}
          onChange={onChange}
          isDisabled={candidates.isLoading || isDisabled}
          placeholder="Type a name, department, or division"
          groupFor={divisionHeading}
          subgroupFor={departmentHeading}
        />
      )}
      {picked ? <p className="mt-1 text-xs text-gray-500">{picked.email}</p> : null}
    </>
  )
}

function grantRequest({ role, picked, place, isNew, newStaff }) {
  if (isNew) {
    return {
      body: { role, kind: 'new', ...newStaff },
      name: `${newStaff.firstName.trim()} ${newStaff.lastName.trim()}`,
    }
  }

  return { body: { role, kind: picked.kind, id: picked.personId, place }, name: picked.name }
}

function GrantAccessDialog({ onGrant, onClose }) {
  const [role, setRole] = useState('')
  const [pickedId, setPickedId] = useState('')
  const [place, setPlace] = useState('')
  const [isNewChosen, setIsNewChosen] = useState(false)
  const [newStaff, setNewStaff] = useState(EMPTY_NEW_STAFF)
  const isOffice = isOfficeRole(role)
  const isNew = isNewChosen && Boolean(role) && !isOffice
  const candidates = useAccessCandidates(true)
  const places = useAccessPlaces(isOffice)
  const grant = useAsyncAction(onGrant, 'Could not grant access')
  const options = useMemo(() => {
    const everyone = candidates.data?.candidates ?? []

    return sortByDivision(isOffice ? everyone.filter((person) => person.kind === 'faculty') : everyone)
  }, [candidates.data, isOffice])
  const picked = options.find((person) => person.id === pickedId) ?? null
  const hasPerson = isNew ? isNewStaffComplete(newStaff) : Boolean(picked)
  const isReady = Boolean(role && hasPerson && (!isOffice || place))

  function changeRole(nextRole) {
    setRole(nextRole)
    setPlace('')

    if (isOfficeRole(nextRole) && picked?.kind !== 'faculty') {
      setPickedId('')
    }
  }

  async function submit() {
    if (!isReady) {
      return
    }

    const outcome = await grant.run(grantRequest({ role, picked, place, isNew, newStaff }))

    if (outcome.isOk) {
      onClose()
    }
  }

  return (
    <ConfirmDialog
      title="Grant access"
      description="Chairs and deans need a department or division. FET roles are set on the FET team, not here."
      confirmLabel="Grant access"
      pendingLabel="Granting..."
      isPending={grant.isPending}
      isConfirmDisabled={!isReady}
      errorMessage={grant.errorMessage}
      onClose={onClose}
      onConfirm={submit}
    >
      <label className="block text-sm font-medium text-badger-700">
        Role
        <select value={role} onChange={(event) => changeRole(event.target.value)} className={FIELD_CLASS}>
          <option value="">Pick a role</option>
          {ACCESS_ROLE_OPTIONS.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
        </select>
      </label>

      {role && !isOffice ? <PersonSourceToggle isNew={isNew} onChange={setIsNewChosen} /> : null}

      {isNew ? (
        <NewStaffFields person={newStaff} onChange={setNewStaff} />
      ) : (
        <ExistingPersonPicker
          candidates={candidates}
          options={options}
          pickedId={pickedId}
          onChange={setPickedId}
          isDisabled={!role}
        />
      )}

      {isOffice ? <PlacePicker role={role} places={places} place={place} onChange={setPlace} /> : null}
      {isOffice && picked && place ? <BannerNote person={picked} role={role} place={place} /> : null}
      <DeanNote role={role} place={place} />
    </ConfirmDialog>
  )
}

export default GrantAccessDialog
