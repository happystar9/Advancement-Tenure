import { FACULTY_PAGE_CLASS } from '../landing/faculty-overview-back.jsx'
import LandingBackButton from '../landing/landing-back-button.jsx'
import LEARN_ACRONYMS from './learn-acronyms.js'
import LearnTopicSection from './learn-topic-section.jsx'

function LearnTopic({ topic, onBack, backLabel, currentStepIndex, links = [] }) {
  return (
    <div className={FACULTY_PAGE_CLASS}>
      <div className="flex flex-wrap items-center gap-2">
        <LandingBackButton onClick={onBack} label={backLabel} />
        {links.map(function renderLink(link) {
          return (
            <LandingBackButton
              key={link.id}
              onClick={link.onClick}
              label={link.label}
              showArrow={false}
            />
          )
        })}
      </div>
      <header>
        <h1 className="text-3xl font-semibold text-badger-800">{topic.title}</h1>
        <p className="mt-2 text-gray-600">{topic.summary}</p>
        <p className="mt-1 text-xs text-gray-400">Source: {topic.source}</p>
      </header>
      <section className="rounded-2xl border border-badger-100 bg-badger-50/70 p-5" aria-label="Acronyms used in review documents">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-badger-800">Acronyms used in review documents</h2>
        <dl className="mt-3 grid gap-2 sm:grid-cols-2">
          {LEARN_ACRONYMS.map(([acronym, definition]) => (
            <div key={acronym} className="text-sm text-gray-700">
              <dt className="inline font-semibold text-badger-800">{acronym}</dt>
              <dd className="inline"> — {definition}</dd>
            </div>
          ))}
        </dl>
      </section>
      {topic.sections.map(function renderSection(section) {
        return (
          <LearnTopicSection
            key={section.id}
            section={section}
            currentStepIndex={currentStepIndex}
          />
        )
      })}
    </div>
  )
}

export default LearnTopic
