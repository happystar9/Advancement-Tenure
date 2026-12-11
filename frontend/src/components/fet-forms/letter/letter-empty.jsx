function LetterEmpty({ canWrite }) {
  return (
    <p className="py-2 text-sm text-gray-500">
      {canWrite
        ? 'No letter uploaded yet.'
        : 'No letter uploaded yet. The FET Lead will upload it.'}
    </p>
  )
}

export default LetterEmpty
