import { FACULTY_PAGE_CLASS } from '../../landing/faculty-overview-back.jsx'
import LandingBackButton from '../../landing/landing-back-button.jsx'
import { requestMasquerade } from '../../../hooks/masquerade/use-masquerade-event.js'
import Masquerade from '../../masquerade.jsx'

function AdminHeader({ onBack, backLabel = 'Back to overview' }) {
  return (
    <div className="flex flex-wrap items-center gap-3">
      {onBack ? <LandingBackButton onClick={onBack} label={backLabel} /> : null}

      <div className="ml-auto flex flex-wrap items-start gap-3">
        <Masquerade onChoose={requestMasquerade} />
      </div>
    </div>
  )
}

function AdminSection({ onBack, backLabel, children }) {
  return (
    <div className={FACULTY_PAGE_CLASS}>
      <AdminHeader onBack={onBack} backLabel={backLabel} />
      {children}
    </div>
  )
}

export { AdminHeader }

export default AdminSection
