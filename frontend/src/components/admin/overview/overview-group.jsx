function OverviewGroup({ title, children }) {
  return (
    <section aria-label={title}>
      <h2 className="-ml-3 text-sm font-semibold uppercase tracking-wide text-badger-600 lg:-ml-6">{title}</h2>
      <div className="mt-3 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">{children}</div>
    </section>
  )
}

export default OverviewGroup
