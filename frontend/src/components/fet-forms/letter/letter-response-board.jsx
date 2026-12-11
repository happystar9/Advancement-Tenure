import { findLetterResponse } from '../../../lib/fet-forms/letter/office-letter-sections.js'
import LetterResponseCard from './letter-response-card.jsx'
import LetterUploaderRow from './letter-uploader-row.jsx'

function ResponseCards({ roles, responses, people = {}, onViewFile }) {
  const columns = roles.length >= 3 ? 'md:grid-cols-3' : 'md:grid-cols-2'

  return (
    <div className={`grid items-stretch gap-3 ${columns}`}>
      {roles.map((role) => (
        <LetterResponseCard
          key={role}
          role={role}
          item={findLetterResponse(responses, role)}
          personName={people?.[role] || ''}
          onViewFile={onViewFile}
        />
      ))}
    </div>
  )
}

function LetterResponseBoard({
  letter,
  responses = [],
  people = {},
  roles,
  onViewFile,
  feedback = null,
  composer = null,
}) {
  return (
    <div className="grid gap-4 rounded-2xl border border-badger-100 bg-white p-4">
      <LetterUploaderRow
        letter={letter}
        onViewFile={onViewFile}
        details={feedback}
      />
      <ResponseCards roles={roles} responses={responses} people={people} onViewFile={onViewFile} />
      {composer ? (
        <div className="border-t border-badger-100 pt-4">{composer}</div>
      ) : null}
    </div>
  )
}

export { ResponseCards }
export default LetterResponseBoard
