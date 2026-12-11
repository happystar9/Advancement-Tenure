import DueStamp from './due-stamp.jsx'
import InfoButton from '../info-button.jsx'

function SectionTitle({ title, info, as: Heading }) {
  return (
    <div className="flex items-center gap-2">
      <Heading className="text-lg font-semibold text-badger-800">{title}</Heading>
      <InfoButton label={info.label} title={info.title} text={info.text} opensRight />
    </div>
  )
}

function SectionTitleHeader({
  title,
  info,
  dueDate,
  isDone = false,
  isDueOverdue = false,
  showTitle = true,
  actions = null,
  as = 'h2',
  isInline = false,
}) {
  const heading = showTitle ? <SectionTitle title={title} info={info} as={as} /> : null

  if (isInline) {
    return (
      <div className="flex flex-wrap items-center gap-3">
        {heading}
        {actions}
        <DueStamp value={dueDate} isDone={isDone} isOverdue={isDueOverdue} className="ml-auto shrink-0" />
      </div>
    )
  }

  return (
    <div className="flex flex-wrap items-start justify-between gap-4">
      <div>
        {heading}
        <DueStamp
          value={dueDate}
          isDone={isDone}
          isOverdue={isDueOverdue}
          className={showTitle ? 'mt-2 w-fit' : 'w-fit'}
        />
      </div>
      {actions}
    </div>
  )
}

export default SectionTitleHeader
