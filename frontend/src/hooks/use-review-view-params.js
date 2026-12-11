import { useSearchParams } from 'react-router-dom'
import useDocActions from './docs/use-doc-actions.js'
import useViewer from './login/use-viewer.js'

function useReviewViewParams() {
  const viewer = useViewer()
  const [searchParams] = useSearchParams()
  const { previewDoc } = useDocActions()

  return {
    viewer,
    searchParams,
    reviewId: searchParams.get('review') || '',
    facultyName: searchParams.get('faculty') || '',
    previewDoc,
  }
}

export default useReviewViewParams
