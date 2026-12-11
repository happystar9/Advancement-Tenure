import { displayReviewType, reviewLabel } from '../../../lib/dossier/review-label.js'
import LandingArrow from '../../landing/landing-arrow.jsx'
import FacultyPhoto from '../../faculty-photo.jsx'

const FET_CARD =
  'flex h-14 w-36 flex-col justify-center rounded-xl border-2 px-3 text-center'
const FACULTY_CARD =
  'flex h-36 w-72 items-center gap-4 rounded-2xl border-2 border-badger-700 bg-white px-4 text-left'

function displayName(value) {
  const name = String(value ?? '').trim()

  if (!name || name === '—') {
    return ''
  }

  return name
}

function isLeadMember(member) {
  return ['lead', 'fet_lead'].includes(String(member?.role ?? '').trim().toLowerCase())
}

function splitRoster(roster) {
  const people = roster ?? []
  const lead = people.find(isLeadMember) ?? null
  const members = people.filter(function notLead(person) {
    return !isLeadMember(person)
  })

  return { lead, members }
}

function unitLine(value, unit) {
  const name = displayName(value)

  if (name) {
    return `${name} ${unit}`
  }

  return `${unit.charAt(0).toUpperCase()}${unit.slice(1)} not on file`
}

function reviewTypeLine(reviewType) {
  const raw = displayName(reviewType)

  if (!raw) {
    return ''
  }

  const label = reviewLabel(raw)

  if (/review$/i.test(label)) {
    return label
  }

  return `${label} review`
}

function fetCardClass(isLead) {
  if (isLead) {
    return `${FET_CARD} border-badger-500 bg-white`
  }

  return `${FET_CARD} border-badger-300 bg-white`
}

function PersonCard({ name, lines, isLead }) {
  return (
    <div className={fetCardClass(isLead)}>
      <p className="truncate text-sm font-semibold leading-tight text-badger-800">{name}</p>
      {lines.map(function renderLine(line) {
        return (
          <p key={line} className="mt-0.5 text-[11px] font-medium leading-tight text-gray-500">
            {line}
          </p>
        )
      })}
    </div>
  )
}

function FacultyCard({ name, department, division, photoUrl }) {
  const label = displayName(name) || 'Faculty member'

  return (
    <div className={FACULTY_CARD}>
      <FacultyPhoto photoUrl={photoUrl} name={displayName(name)} />
      <div className="min-w-0">
        <h1 className="text-base font-semibold leading-tight text-badger-800">{label}</h1>
        <p className="mt-1.5 text-xs text-gray-600">{unitLine(division, 'division')}</p>
        <p className="mt-0.5 text-xs text-gray-600">{unitLine(department, 'department')}</p>
      </div>
    </div>
  )
}

function SideLabel({ children }) {
  return (
    <p className="mb-2 h-4 text-center text-xs font-semibold uppercase tracking-wide text-gray-500">
      {children}
    </p>
  )
}

function ReviewHeading({ reviewType }) {
  const typeLine = reviewTypeLine(reviewType)

  if (!typeLine) {
    return null
  }

  return (
    <header className="mb-4 text-center">
      <p className="text-lg font-semibold text-badger-800">{typeLine}</p>
    </header>
  )
}

function MemberStem({ isFirst, isLast, isOnly }) {
  if (isOnly) {
    return <div className="h-5 w-0.5 bg-badger-300" aria-hidden="true" />
  }

  const barSide = isFirst ? 'left-1/2 right-0' : isLast ? 'left-0 right-1/2' : 'left-0 right-0'

  return (
    <div className="relative h-5 w-full" aria-hidden="true">
      <div className={`absolute top-0 h-0.5 bg-badger-300 ${barSide}`} />
      <div className="absolute top-0 left-1/2 h-5 w-0.5 -translate-x-1/2 bg-badger-300" />
    </div>
  )
}

function EmptyFetCard() {
  return (
    <div
      className={`${FET_CARD} items-center border-dashed border-badger-300 bg-white text-xs font-medium text-badger-700`}
    >
      No FET assigned
    </div>
  )
}

function FetTree({ lead, members }) {
  if (!lead && members.length === 0) {
    return <EmptyFetCard />
  }

  return (
    <div className="flex flex-col items-center">
      {lead ? (
        <PersonCard
          name={displayName(lead.name) || 'FET lead'}
          lines={['FET lead']}
          isLead
        />
      ) : null}
      {lead && members.length > 0 ? (
        <div className="h-4 w-0.5 bg-badger-300" aria-hidden="true" />
      ) : null}
      {members.length > 0 ? (
        <ul className="flex flex-nowrap justify-center">
          {members.map(function renderMember(person, index) {
            return (
              <li key={person.id || `${person.name}-${index}`} className="flex w-40 flex-col items-center">
                {lead || members.length > 1 ? (
                  <MemberStem
                    isFirst={index === 0}
                    isLast={index === members.length - 1}
                    isOnly={members.length === 1}
                  />
                ) : null}
                <PersonCard
                  name={displayName(person.name) || 'FET member'}
                  lines={['FET member']}
                />
              </li>
            )
          })}
        </ul>
      ) : null}
    </div>
  )
}

function ReviewingArrow() {
  return (
    <div className="flex w-[5.5rem] flex-col items-center justify-center gap-1 lg:self-center lg:-translate-x-8">
      <p className="text-center text-[11px] font-semibold text-badger-800">Reviewing</p>
      <div className="hidden w-full lg:block">
        <LandingArrow direction="right" isFilled isLarge isMuted />
      </div>
      <div className="lg:hidden">
        <LandingArrow direction="down" className="h-12" isFilled isLarge isMuted />
      </div>
    </div>
  )
}

function FetTeamGraphic({ team }) {
  const { lead, members } = splitRoster(team?.roster)
  const facultyName = displayName(team?.faculty)
  const caption = lead || members.length
    ? `Faculty Evaluation Team reviewing ${facultyName || 'a faculty member'}`
    : 'Faculty and Faculty Evaluation Team assignments'

  return (
    <figure className="overflow-x-auto px-1">
      <figcaption className="sr-only">{caption}</figcaption>
      <ReviewHeading reviewType={displayReviewType(team)} />
      <div className="flex min-w-min flex-col items-center justify-center gap-4 lg:flex-row lg:items-start lg:gap-8">
        <section className="flex flex-col items-center">
          <SideLabel>Faculty Evaluation Team</SideLabel>
          <FetTree lead={lead} members={members} />
        </section>
        <ReviewingArrow />
        <section className="flex flex-col items-center lg:-ml-8">
          <SideLabel>Under review</SideLabel>
          <FacultyCard
            name={facultyName}
            department={team?.department}
            division={team?.division}
            photoUrl={team?.photoUrl}
          />
        </section>
      </div>
    </figure>
  )
}

export { FacultyCard, ReviewingArrow, SideLabel }
export default FetTeamGraphic
