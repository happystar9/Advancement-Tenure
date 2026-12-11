import InfoButton from '../../info-button.jsx'
import { FORM_C_TYPE_INFO } from '../../../lib/fet-forms/form-c-types.js'
import { COMPREHENSIVE_INFO_BUTTON } from '../../../lib/fet-forms/comprehensive-info.js'
import { LETTER_INFO } from '../letter/letter-header.jsx'
import DueStamp from '../due-stamp.jsx'
import { orNotOnFile } from '../../../lib/blank-value.js'

const PAGE_COPY = {
  comprehensive: {
    heading: 'Comprehensive Review for',
    ...COMPREHENSIVE_INFO_BUTTON,
  },
  observation: {
    heading: 'Course Observations for',
    label: 'About teaching modalities',
    title: 'Course observation modalities',
    text: FORM_C_TYPE_INFO,
  },
  letter: {
    heading: 'Letter of Recommendation for',
    label: 'About letter of recommendation',
    title: 'Letter of recommendation',
    text: LETTER_INFO,
  },
}

function pageHeading(page, facultyName) {
  const name = orNotOnFile(facultyName)
  const copy = PAGE_COPY[page]

  if (!copy) {
    return name
  }

  return `${copy.heading} ${name}`
}

function CandidateReviewHeader({ facultyName, page, reviewType, department, division, actions, dueDate, isDueDone = false, isDueOverdue = false, footerActions }) {
  const info = PAGE_COPY[page]

  return (
    <header className="grid gap-1">
      <p className="text-sm font-semibold uppercase tracking-widest text-orange-600">
        {orNotOnFile(reviewType)}
      </p>
      <div className="flex flex-wrap items-center gap-3">
        <div className="flex items-center gap-2">
          <h1 className="text-2xl font-semibold text-badger-800">{pageHeading(page, facultyName)}</h1>
          {info ? (
            <InfoButton
              label={info.label}
              title={info.title}
              text={info.text}
              opensRight
            />
          ) : null}
        </div>
        {actions}
        <DueStamp value={dueDate} isDone={isDueDone} isOverdue={isDueOverdue} className="ml-auto shrink-0" />
      </div>
      <p className="text-sm text-gray-600">
        <span className="font-medium text-gray-700">Department:</span> {orNotOnFile(department)}
      </p>
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm text-gray-600">
          <span className="font-medium text-gray-700">Division:</span> {orNotOnFile(division)}
        </p>
        {footerActions ? <div className="shrink-0">{footerActions}</div> : null}
      </div>
    </header>
  )
}

export default CandidateReviewHeader
