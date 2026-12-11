import RowCard from '../row-card.jsx'

function FetDetailCard({ description = '', className = '', children }) {
  return (
    <RowCard
      className={className}
      borderClass="border-2 border-badger-300"
      surfaceClass="bg-badger-50"
    >
      {description ? (
        <p className="px-4 py-4 text-sm leading-relaxed text-gray-600">{description}</p>
      ) : null}
      {children}
    </RowCard>
  )
}

export default FetDetailCard
