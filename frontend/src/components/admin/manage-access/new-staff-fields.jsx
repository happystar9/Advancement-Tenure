const FIELD_CLASS = 'mt-1 w-full rounded-lg border border-badger-200 bg-white px-2.5 py-1.5 text-sm text-gray-800'
const LABEL_CLASS = 'mt-3 block text-sm font-medium text-badger-700'

function NewStaffFields({ person, onChange }) {
  function update(key, value) {
    onChange({ ...person, [key]: value })
  }

  return (
    <div>
      <div className="grid grid-cols-1 gap-x-3 sm:grid-cols-2">
        <label className={LABEL_CLASS}>
          First name
          <input
            type="text"
            maxLength={64}
            value={person.firstName}
            onChange={(event) => update('firstName', event.target.value)}
            className={FIELD_CLASS}
          />
        </label>
        <label className={LABEL_CLASS}>
          Last name
          <input
            type="text"
            maxLength={64}
            value={person.lastName}
            onChange={(event) => update('lastName', event.target.value)}
            className={FIELD_CLASS}
          />
        </label>
      </div>
      <label className={LABEL_CLASS}>
        Email
        <input
          type="email"
          maxLength={128}
          value={person.email}
          onChange={(event) => update('email', event.target.value)}
          className={FIELD_CLASS}
        />
      </label>
      <p className="mt-1 text-xs text-gray-500">
        Use the email they sign in with. They can sign in once this is saved.
      </p>
    </div>
  )
}

export default NewStaffFields
