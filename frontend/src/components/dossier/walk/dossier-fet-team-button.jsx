import { useState } from 'react'
import { formatDate } from '../../../lib/format-date.js'
import FileDialog from '../../docs/file-dialog.jsx'

function teamMembers(members) {
  return [...(members ?? [])].sort(function leadFirst(left, right) {
    if (left.role === right.role) {
      return 0
    }

    return left.role === 'Lead' ? -1 : 1
  })
}

function memberDetail(member) {
  return [member.department, member.division].filter(Boolean).join(' · ')
}

function assignedDate(value) {
  const label = formatDate(value, { empty: '' })

  if (!label) {
    return ''
  }

  return label
}

function TeamList({ members }) {
  if (members.length === 0) {
    return <p className="mt-4 text-sm text-gray-600">No FET assigned yet.</p>
  }

  return (
    <ul className="mt-4 divide-y divide-badger-100">
      {members.map(function renderMember(member) {
        const detail = memberDetail(member)

        return (
          <li key={member.id} className="flex items-center justify-between gap-3 py-3">
            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-badger-800">{member.name}</p>
              {detail ? <p className="truncate text-xs text-gray-500">{detail}</p> : null}
            </div>
            <p className="shrink-0 text-xs font-medium text-gray-600">{member.role}</p>
          </li>
        )
      })}
    </ul>
  )
}

function DossierFetTeamButton({ members, assignedOn }) {
  const [isOpen, setIsOpen] = useState(false)
  const team = teamMembers(members)
  const assigned = assignedDate(assignedOn)

  return (
    <div className="flex shrink-0 flex-col items-end">
      <button
        type="button"
        onClick={() => setIsOpen(true)}
        className="cursor-pointer rounded-xl border border-badger-300 bg-white px-4 py-2 text-sm font-semibold text-badger-800 hover:bg-badger-50"
      >
        Your Assigned FET
      </button>
      {assigned ? <p className="mt-1 text-right text-sm text-gray-600">FET assigned on {assigned}</p> : null}
      {isOpen ? (
        <FileDialog
          title="Your Assigned FET"
          description={assigned ? `Assigned on ${assigned}` : ''}
          onClose={() => setIsOpen(false)}
        >
          <TeamList members={team} />
        </FileDialog>
      ) : null}
    </div>
  )
}

export default DossierFetTeamButton
