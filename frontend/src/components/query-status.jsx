import StatusPage from './fet-forms/status-page.jsx'

function renderContent(children) {
  return typeof children === 'function' ? children() : children
}

function QueryStatus({
  isLoading = false,
  hasError = false,
  loadingMessage,
  errorMessage,
  wrapper: Wrapper,
  children,
}) {
  if (!Wrapper) {
    if (isLoading) {
      return <StatusPage message={loadingMessage} />
    }

    if (hasError) {
      return <StatusPage message={errorMessage} />
    }

    return renderContent(children)
  }

  if (isLoading) {
    return (
      <Wrapper>
        <p className="text-sm text-gray-500">{loadingMessage}</p>
      </Wrapper>
    )
  }

  if (hasError) {
    return (
      <Wrapper>
        <p className="text-sm text-red-700">{errorMessage}</p>
      </Wrapper>
    )
  }

  return renderContent(children)
}

export default QueryStatus
