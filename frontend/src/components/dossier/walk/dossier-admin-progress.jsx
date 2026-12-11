import LandingBackButton from '../../landing/landing-back-button.jsx'

function statusCopy(status) {
  if (status === 'done') {
    return 'Administration has finished this packet.'
  }

  if (status === 'waiting') {
    return 'The FET has submitted this packet. It is with administration.'
  }

  return 'The FET has not submitted this packet.'
}

function DossierAdminProgress({ onBack, status = 'idle' }) {
  const isWaiting = status === 'waiting' || status === 'done'

  return (
    <div className="mt-8">
      {onBack ? <LandingBackButton onClick={onBack} /> : null}
      <p className={`${onBack ? 'mt-3 ' : ''}text-sm font-medium ${isWaiting ? 'text-badger-800' : 'text-red-700'}`}>
        {statusCopy(status)}
      </p>
    </div>
  )
}

export default DossierAdminProgress
