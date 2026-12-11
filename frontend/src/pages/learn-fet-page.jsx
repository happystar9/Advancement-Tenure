import { useNavigate, useSearchParams } from 'react-router-dom'
import { facultyLandingPath } from '../lib/landing/landing-params.js'
import LearnTopic from '../components/learn/learn-topic.jsx'
import LEARN_TOPICS from '../components/learn/learn-topics.js'
import useDossier from '../hooks/dossier/use-dossier.js'
import useViewer from '../hooks/login/use-viewer.js'
import { isFetRole } from '../lib/login/role-path.js'
import useLearnPlace from '../hooks/learn/use-learn-place.js'
import useSearchParamEdit from '../hooks/use-search-param-edit.js'

const FET_OVERVIEW_ID = 'fet-review'

function topicById(topicId) {
  return LEARN_TOPICS.find((entry) => entry.id === topicId)
}

function LearnFetPage() {
  const navigate = useNavigate()
  const viewer = useViewer()
  const [searchParams] = useSearchParams()
  const editSearchParams = useSearchParamEdit()
  const facultyId = viewer.facultyId
  const dossier = useDossier(facultyId)
  const place = useLearnPlace(facultyId, dossier)
  const cameFromTeam = isFetRole(viewer.roleName)
  const requestedId = searchParams.get('topic')
  const topic = topicById(requestedId) || topicById(FET_OVERVIEW_ID)

  function openTopic(topicId) {
    editSearchParams({ set: { topic: topicId } })
  }

  function backToOverview() {
    editSearchParams({ remove: ['topic'] })
  }

  function backToTeam() {
    editSearchParams({ remove: ['view', 'topic'] })
  }

  function backToFaculty() {
    navigate(facultyLandingPath(searchParams))
  }

  function onBack() {
    if (cameFromTeam) {
      backToTeam()
      return
    }

    backToFaculty()
  }

  function topicLink(topicId, label, onClick) {
    return { id: topicId, label, onClick }
  }

  function topicLinks() {
    const links = [
      topicLink(FET_OVERVIEW_ID, 'Learn about a FET', backToOverview),
      topicLink('fet-member', 'Learn about FET Member', function openMember() {
        openTopic('fet-member')
      }),
      topicLink('fet-lead', 'Learn about FET Lead', function openLead() {
        openTopic('fet-lead')
      }),
    ]

    return links.filter(function isOtherTopic(link) {
      return link.id !== topic.id
    })
  }

  return (
    <LearnTopic
      topic={topic}
      onBack={onBack}
      backLabel={cameFromTeam ? 'Back to review steps' : 'Back to overview'}
      currentStepIndex={topic.id === place.topicId ? place.stepIndex : -1}
      links={topicLinks()}
    />
  )
}

export default LearnFetPage
