import { useState } from 'react'

function useFetTeamLayout(view, teamViews) {
  const [layout, setLayout] = useState('list')

  if (!teamViews.has(view) && layout !== 'list') {
    setLayout('list')
  }

  return [layout, setLayout]
}

export default useFetTeamLayout
