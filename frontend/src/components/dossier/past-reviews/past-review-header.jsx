function PastReviewHeader({ eyebrow = 'Past review', title, subtitle = null, aside = null }) {
  return (
    <header className="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p className="text-sm font-semibold tracking-wide text-gray-500 uppercase">{eyebrow}</p>
        <h1 className="mt-1 text-2xl font-semibold text-badger-800">{title}</h1>
        {subtitle ? <p className="mt-2 text-sm text-gray-600">{subtitle}</p> : null}
      </div>
      {aside}
    </header>
  )
}

export default PastReviewHeader
