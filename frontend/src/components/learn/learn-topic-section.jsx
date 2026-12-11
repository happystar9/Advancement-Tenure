function PolicyRef({ value }) {
  return <span className="ml-2 whitespace-nowrap text-xs text-gray-400">Policy {value}</span>
}

function OrderedItem({ item, number, isHere }) {
  return (
    <li className={`flex gap-3 rounded-xl ${isHere ? 'bg-orange-50 px-3 py-2 ring-2 ring-orange-400' : ''}`}>
      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-orange-100 text-xs font-semibold text-orange-700">
        {number}
      </span>
      <div className="text-sm leading-6 text-gray-700">
        {isHere ? (
          <p className="text-[11px] font-bold uppercase tracking-wide text-orange-600">You Are Here</p>
        ) : null}
        <p>
          {item.text}
          <PolicyRef value={item.ref} />
        </p>
        {item.timing ? (
          <p className="mt-1 inline-block rounded-md bg-badger-50 px-2 py-0.5 text-xs font-semibold text-badger-700">
            {item.timing}
          </p>
        ) : null}
      </div>
    </li>
  )
}

function BulletItem({ item }) {
  return (
    <li className="flex gap-3 text-sm leading-6 text-gray-700">
      <span className="mt-2.5 h-1.5 w-1.5 shrink-0 rounded-full bg-orange-400" aria-hidden="true" />
      <p>
        {item.text}
        <PolicyRef value={item.ref} />
      </p>
    </li>
  )
}

function LearnTopicSection({ section, currentStepIndex = -1 }) {
  const ListTag = section.isOrdered ? 'ol' : 'ul'

  return (
    <section className="rounded-2xl border border-badger-100 bg-white p-6 shadow-md" aria-labelledby={`learn-${section.id}`}>
      <h2 id={`learn-${section.id}`} className="text-lg font-semibold text-badger-800">
        {section.heading}
      </h2>
      <ListTag className="mt-4 grid gap-3">
        {section.items.map(function renderItem(item, index) {
          return section.isOrdered ? (
            <OrderedItem
              key={item.text}
              item={item}
              number={index + 1}
              isHere={section.id === 'steps' && index === currentStepIndex}
            />
          ) : (
            <BulletItem key={item.text} item={item} />
          )
        })}
      </ListTag>
    </section>
  )
}

export default LearnTopicSection
