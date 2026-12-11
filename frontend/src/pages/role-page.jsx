import { useSearchParams } from 'react-router-dom'
import DossierActionPlan from '../components/dossier/walk/dossier-action-plan.jsx'
import FacultyDossierPanel from '../components/dossier/faculty-dossier-panel.jsx'
import useDossier from '../hooks/dossier/use-dossier.js'
import useViewer from '../hooks/login/use-viewer.js'
import { isFetRole } from '../lib/login/role-path.js'
import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import { formatRoleLabel } from '../lib/role/format-role-label.js'
import ChairPage from './chair-page.jsx'
import DeanPage from './dean-page.jsx'
import FetFormsPage from './fet-forms-page.jsx'
import { ROLE_TABLES } from '../lib/table/role-tables.js'
import RoleTablesPanel from '../components/role/role-tables-panel.jsx'
import AdminPeoplePage from './admin-people-page.jsx'
import FacultyLandingPage from './faculty-landing-page.jsx'
import FacultyLetterPage from './faculty-letter-page.jsx'
import FacultyMaterialPreviewPage from './faculty-material-preview-page.jsx'
import LearnFetPage from './learn-fet-page.jsx'
import LearnReviewsPage from './learn-reviews-page.jsx'
import PastReviewsPage from './past-reviews-page.jsx'

function FetLetterPage({ facultyId }) {
  const { facultyName } = useDossier(facultyId)
  const [searchParams] = useSearchParams()

  return (
    <FacultyLetterPage
      facultyName={facultyName || ''}
      initialSection={searchParams.get('responseSection') || ''}
      initialObservationId={searchParams.get('responseItem') || ''}
    />
  )
}

function FetMaterialPreviewPage({ facultyId }) {
  const { facultyName } = useDossier(facultyId)
  const [searchParams] = useSearchParams()

  return (
    <FacultyMaterialPreviewPage
      material={searchParams.get('material') || ''}
      itemId={searchParams.get('responseItem') || ''}
      facultyName={facultyName || ''}
    />
  )
}

function RolePage() {
  const viewer = useViewer()
  const roleName = viewer.roleName
  const [searchParams] = useSearchParams()
  const facultyId = viewer.facultyId
  const label = formatRoleLabel(roleName ?? '')
  const hasTables = Boolean(ROLE_TABLES[roleName])
  const isDossier = roleName === 'faculty_member'
  const view = searchParams.get('view')

  if (roleName === 'admin') {
    return <AdminPeoplePage />
  }

  if (isDossier && view === 'past-reviews') {
    return <PastReviewsPage facultyId={facultyId} />
  }

  if (isDossier && view === 'past-review') {
    return <PastReviewsPage facultyId={facultyId} isDetail />
  }

  if (isDossier && view === 'fet-letter') {
    return <FetLetterPage facultyId={facultyId} />
  }

  if (isDossier && view === 'fet-material-preview') {
    return <FetMaterialPreviewPage facultyId={facultyId} />
  }

  if (isDossier && view === 'learn') {
    return <LearnReviewsPage />
  }

  if (isDossier && view === 'learn-fet') {
    return <LearnFetPage />
  }

  // A chair or dean opening their own Action Plan from the faculty dashboard keeps their office role.
  if (view === 'action-plan' && (isDossier || facultyId)) {
    return <DossierActionPlan facultyId={facultyId} />
  }

  if (isDossier) {
    if (!view && searchParams.get('landing') === '1') return <FacultyLandingPage />
    return facultyId ? (
      <FacultyDossierPanel facultyId={facultyId} />
    ) : (
      <div className="flex min-h-[calc(100svh-8rem)] items-center justify-center px-6 py-16">
        <h1 className="text-2xl font-medium text-badger-800">My Dossier</h1>
      </div>
    )
  }

  if (roleName === 'department_chair') {
    return <ChairPage facultyId={facultyId} />
  }

  if (roleName === 'division_dean') {
    return <DeanPage facultyId={facultyId} />
  }

  if (isFetRole(roleName)) {
    if (view === 'learn-fet') {
      return <LearnFetPage />
    }

    if (view === 'learn') {
      return <LearnReviewsPage />
    }

    return <FetFormsPage />
  }

  if (hasTables) {
    return (
      <div className={FACULTY_PAGE_CLASS}>
        <h1 className="text-xl font-semibold text-badger-800">{label}</h1>
        <RoleTablesPanel roleName={roleName} facultyId={facultyId} />
      </div>
    )
  }

  return (
    <div className="flex min-h-[calc(100svh-8rem)] items-center justify-center px-6 py-16">
      <h1 className="text-2xl font-medium text-badger-800">{label}</h1>
    </div>
  )
}

export default RolePage
