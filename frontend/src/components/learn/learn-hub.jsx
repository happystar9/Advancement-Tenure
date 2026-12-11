import { formatDate } from '../../lib/format-date.js'
import FacultyOverviewBack, { FACULTY_PAGE_CLASS } from '../landing/faculty-overview-back.jsx'
import LandingBackButton from '../landing/landing-back-button.jsx'
import useAssignedReviews from '../../hooks/fet-forms/page/use-assigned-reviews.js'
import useSwitchRole from '../../hooks/login/use-switch-role.js'
import useToast from '../../hooks/use-toast.js'

const CARD_CLASS =
  'group flex cursor-pointer flex-col rounded-2xl border border-badger-100 bg-white p-6 text-left shadow-md transition duration-200 hover:-translate-y-0.5 hover:border-orange-300 hover:shadow-lg'

const GENERAL_IDS = ['dossier', 'fet-review']
const REVIEW_IDS = ['interim-review', 'tenure-review', 'rank-advancement']
const ROLE_SECTIONS = [
  { title: 'FET Lead', topicId: 'fet-lead', place: 'lead' },
  { title: 'FET Member', topicId: 'fet-member', place: 'member' },
]

function TopicCard({ topic, onOpen }) {
  return (
    <button type="button" onClick={onOpen} className={CARD_CLASS}>
      <p className="text-xl font-semibold text-badger-800">{topic.title}</p>
      <p className="mt-2 text-sm text-gray-600">{topic.summary}</p>
      <span className="mt-auto pt-4 text-xs font-semibold text-orange-600">Open</span>
    </button>
  )
}

function HubSection({ title, children }) {
  return (
    <section aria-label={title} className="mt-8">
      <h2 className="text-sm font-semibold uppercase tracking-widest text-orange-600">{title}</h2>
      <div className="mt-3 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">{children}</div>
    </section>
  )
}

function TopicSection({ title, topics, onOpenTopic }) {
  return (
    <HubSection title={title}>
      {topics.map(function renderTopic(topic) {
        return (
          <TopicCard key={topic.id} topic={topic} onOpen={() => onOpenTopic(topic.id)} />
        )
      })}
    </HubSection>
  )
}

function teamPlace(team, facultyId) {
  const member = (team.roster ?? []).find((person) => String(person.id) === String(facultyId))

  return member?.role === 'Lead' ? 'lead' : 'member'
}

function teamDetail(team) {
  const due = team.due ? `Due ${formatDate(team.due)}` : ''

  return [team.reviewTypeLabel || team.reviewFor, due].filter(Boolean).join(' · ')
}

function FetRoleSection({ title, topic, teams, isLoading, hasError, onOpenTopic, onOpen }) {
  return (
    <HubSection title={title}>
      {topic ? (
        <TopicCard topic={topic} onOpen={() => onOpenTopic(topic.id)} />
      ) : null}
      {isLoading ? <p className="text-sm text-gray-500">Loading reviews...</p> : null}
      {hasError ? <p className="text-sm text-gray-500">Could not load these reviews.</p> : null}
      {teams.map(function renderTeam(team) {
        return (
          <button key={team.reviewId} type="button" onClick={() => onOpen(team)} className={CARD_CLASS}>
            <p className="text-xl font-semibold text-badger-800">{team.faculty}</p>
            <p className="mt-2 text-sm text-gray-600">{teamDetail(team)}</p>
          </button>
        )
      })}
    </HubSection>
  )
}

function topicsFor(topics, ids) {
  return ids.map((id) => topics.find((topic) => topic.id === id)).filter(Boolean)
}

function LearnHub({
  topics,
  onOpenTopic,
  facultyId,
  onBack,
  backLabel = 'Back to review steps',
  showAssignedReviews = true,
}) {
  const switchRole = useSwitchRole()
  const showToast = useToast()
  const assigned = useAssignedReviews(showAssignedReviews ? facultyId : null)
  const leadTeams = assigned.teams.filter((team) => teamPlace(team, facultyId) === 'lead')
  const memberTeams = assigned.teams.filter((team) => teamPlace(team, facultyId) === 'member')

  function openTeam(team) {
    const roleName = teamPlace(team, facultyId) === 'lead' ? 'fet_lead' : 'fet_member'

    switchRole(roleName, '/home', { reviewId: team.reviewId, dossierId: null }).catch((error) => {
      showToast(error?.message || 'Could not switch role', 'error')
    })
  }

  return (
    <div className={FACULTY_PAGE_CLASS}>
      {onBack ? (
        <LandingBackButton onClick={onBack} label={backLabel} />
      ) : (
        <FacultyOverviewBack />
      )}
      <header>
        <p className="text-sm font-semibold uppercase tracking-widest text-orange-600">Review training</p>
        <h1 className="mt-2 text-3xl font-semibold text-badger-800">Learn about reviews</h1>
        <p className="mt-2 text-gray-600">
          Pick a topic to learn how it works, what you need, and who is involved.
        </p>
      </header>
      <TopicSection
        title="General"
        topics={topicsFor(topics, GENERAL_IDS)}
        onOpenTopic={onOpenTopic}
      />
      <TopicSection
        title="Reviews"
        topics={topicsFor(topics, REVIEW_IDS)}
        onOpenTopic={onOpenTopic}
      />
      {ROLE_SECTIONS.map(function renderRole(section) {
        const teams = showAssignedReviews
          ? section.place === 'lead'
            ? leadTeams
            : memberTeams
          : []

        return (
          <FetRoleSection
            key={section.topicId}
            title={section.title}
            topic={topics.find((entry) => entry.id === section.topicId)}
            teams={teams}
            isLoading={showAssignedReviews && assigned.isLoading}
            hasError={showAssignedReviews && assigned.hasError}
            onOpenTopic={onOpenTopic}
            onOpen={openTeam}
          />
        )
      })}
    </div>
  )
}

export default LearnHub
