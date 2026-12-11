import { useNavigate, useSearchParams } from 'react-router-dom'
import { copyLandingParams } from '../lib/landing/landing-params.js'
import LearnHub from '../components/learn/learn-hub.jsx'
import LearnTopic from '../components/learn/learn-topic.jsx'
import LEARN_TOPICS from '../components/learn/learn-topics.js'
import useDossier from '../hooks/dossier/use-dossier.js'
import useLearnPlace from '../hooks/learn/use-learn-place.js'
import useViewer from '../hooks/login/use-viewer.js'
import { isFetRole } from '../lib/login/role-path.js'
import useSearchParamEdit from '../hooks/use-search-param-edit.js'

function dossierPath(searchParams) {
  const next = new URLSearchParams()

  copyLandingParams(next, searchParams)
  const query = next.toString()

  return query ? `/home?${query}` : '/home'
}

function LearnReviewsPage() {
  const navigate = useNavigate()
  const viewer = useViewer()
  const [searchParams] = useSearchParams()
  const editSearchParams = useSearchParamEdit()
  const facultyId = viewer.facultyId
  const cameFromTeam = isFetRole(viewer.roleName)
  const dossier = useDossier(facultyId)
  const place = useLearnPlace(facultyId, dossier)
  const topic = LEARN_TOPICS.find((entry) => entry.id === searchParams.get('topic'))
  const cameFromDossier = searchParams.get('from') === 'dossier' && topic?.id === 'dossier'

  function openTopic(topicId) {
    editSearchParams({ set: { topic: topicId }, remove: ['from'] })
  }

  function closeTopic() {
    editSearchParams({ remove: ['topic', 'from'] })
  }

  function backToTeam() {
    editSearchParams({ remove: ['view', 'topic', 'from'] })
  }

  function backFromTopic() {
    if (cameFromDossier) {
      navigate(dossierPath(searchParams))
      return
    }

    closeTopic()
  }

  if (topic) {
    return (
      <LearnTopic
        topic={topic}
        onBack={backFromTopic}
        backLabel={cameFromDossier ? 'Back to dossier' : 'Back to topics'}
        currentStepIndex={topic.id === place.topicId ? place.stepIndex : -1}
      />
    )
  }

  return (
    <LearnHub
      topics={LEARN_TOPICS}
      onOpenTopic={openTopic}
      facultyId={facultyId}
      onBack={cameFromTeam ? backToTeam : undefined}
      showAssignedReviews={!cameFromTeam}
    />
  )
}

export default LearnReviewsPage
