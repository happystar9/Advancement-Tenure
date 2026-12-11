function FormNoticeBlock({ error, notice, isError, saveError }) {
  return (
    <>
      {error ? (
        <p role="status" className="mt-4 text-sm text-red-700">
          {error}
        </p>
      ) : null}
      {notice && isError ? (
        <ul role="status" className="mt-4 list-disc space-y-1 pl-5 text-sm text-red-700">
          {notice.split('\n').filter(Boolean).map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      ) : null}
      {notice && !isError ? (
        <p role="status" className="mt-4 rounded-lg bg-green-50 px-4 py-3 text-sm text-green-800">
          {notice}
        </p>
      ) : null}
      {saveError ? (
        <p role="alert" className="mt-4 text-sm text-red-700">
          {saveError}
        </p>
      ) : null}
    </>
  )
}

export default FormNoticeBlock
