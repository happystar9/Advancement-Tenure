function RowDetailEmpty({ title }) {
  return (
    <div className="rounded-xl border border-badger-100 p-5">
      <h4 className="text-sm font-semibold text-badger-800">{title}</h4>
      <p className="mt-2 text-sm text-gray-500">No information available yet.</p>
    </div>
  )
}

export default RowDetailEmpty
