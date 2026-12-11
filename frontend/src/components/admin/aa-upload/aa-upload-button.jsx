import { useState } from 'react'
import AaUploadDialog from './aa-upload-dialog.jsx'
import { PRIMARY_BUTTON } from '../../button-styles.js'

function AaUploadButton({ section, row, viewer, onUploaded, className = PRIMARY_BUTTON }) {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <>
      <button type="button" onClick={() => setIsOpen(true)} className={className}>
        {section.uploadLabel}
      </button>
      {isOpen ? (
        <AaUploadDialog
          section={section}
          viewer={viewer}
          facultyId={row.facultyId ?? row.id}
          facultyName={row.name}
          onClose={() => setIsOpen(false)}
          onUploaded={onUploaded}
        />
      ) : null}
    </>
  )
}

export default AaUploadButton
