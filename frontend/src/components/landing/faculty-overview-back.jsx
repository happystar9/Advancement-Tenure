import { useNavigate, useSearchParams } from 'react-router-dom'
import LandingBackButton from './landing-back-button.jsx'
import { facultyLandingPath } from '../../lib/landing/landing-params.js'

function FacultyOverviewBack({ label = 'Back to overview' }) {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()

  function goToOverview() {
    navigate(facultyLandingPath(searchParams))
  }

  return <LandingBackButton onClick={goToOverview} label={label} />
}

const PAGE_SHELL_CLASS = 'mx-auto w-full max-w-6xl px-6 py-10'
const FACULTY_PAGE_CLASS = 'mx-auto grid w-full max-w-6xl gap-8 px-6 py-10'

function FacultyDrillIn({ children }) {
  return (
    <div className={FACULTY_PAGE_CLASS}>
      <FacultyOverviewBack />
      <div>{children}</div>
    </div>
  )
}

export { FACULTY_PAGE_CLASS, PAGE_SHELL_CLASS, FacultyDrillIn }
export default FacultyOverviewBack
