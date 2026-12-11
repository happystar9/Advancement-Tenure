function TableHeading({ title, subtitle, isStacked = false }) {
  if (!title) {
    return <span />
  }

  return (
    <div className={isStacked ? 'basis-full' : undefined}>
      <h2 className="text-lg font-semibold text-badger-800">{title}</h2>
      {subtitle ? <p className="mt-1 max-w-md whitespace-normal text-sm text-gray-500">{subtitle}</p> : null}
    </div>
  )
}

export default TableHeading
