import { useState } from 'react'

// Every profile photo is the same 5:6 rounded portrait; callers only choose the width.
const PHOTO_CLASS = 'aspect-[5/6] shrink-0 rounded-xl border border-badger-100 bg-badger-50 object-cover'
const DEFAULT_SIZE_CLASS = 'w-20'

function BlankPhoto({ label, sizeClass }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 80 96"
      preserveAspectRatio="xMidYMax slice"
      role="img"
      aria-label={label}
      className={`${PHOTO_CLASS} ${sizeClass} text-badger-200`}
    >
      <circle cx="40" cy="36" r="16" fill="currentColor" />
      <path d="M10 96c0-18 13.4-31 30-31s30 13 30 31Z" fill="currentColor" />
    </svg>
  )
}

function FacultyPhoto({ photoUrl, name, sizeClass = DEFAULT_SIZE_CLASS }) {
  const [failedUrl, setFailedUrl] = useState('')
  const label = name ? `Photo of ${name}` : 'Faculty photo'

  if (!photoUrl || failedUrl === photoUrl) {
    return <BlankPhoto label={label} sizeClass={sizeClass} />
  }

  return (
    <img
      src={photoUrl}
      alt={label}
      onError={() => setFailedUrl(photoUrl)}
      className={`${PHOTO_CLASS} ${sizeClass}`}
    />
  )
}

export default FacultyPhoto
