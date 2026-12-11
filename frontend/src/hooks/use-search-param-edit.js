import { useSearchParams } from 'react-router-dom'

function useSearchParamEdit() {
  const [searchParams, setSearchParams] = useSearchParams()

  function edit({ set = {}, remove = [] } = {}, options) {
    const next = new URLSearchParams(searchParams)

    for (const key of remove) {
      next.delete(key)
    }

    for (const [key, value] of Object.entries(set)) {
      next.set(key, value)
    }

    setSearchParams(next, options)
  }

  return edit
}

export default useSearchParamEdit
