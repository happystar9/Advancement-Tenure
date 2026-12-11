import Pill from '../pill.jsx'

const GLOW_CLASS = 'inline-flex shadow-[0_0_10px_2px_rgba(34,197,94,0.45)]'

// A file that is on file glows green so it stands out from the faculty who have none.
function OnFilePill({ isOnFile, missingLabel = 'None' }) {
  if (isOnFile) {
    return <Pill tone="green" hasRing className={GLOW_CLASS}>On file</Pill>
  }

  return <Pill className="inline-flex">{missingLabel}</Pill>
}

export default OnFilePill
