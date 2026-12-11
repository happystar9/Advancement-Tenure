import { useState } from 'react'
import FileUploadModal from '../../docs/file-upload-modal.jsx'
import { canChangeLetterFiles } from '../../../lib/fet-forms/letter/recommendation-letter.js'
import { LETTER_ALLOWED_TYPES } from '../../../lib/fet-forms/shared/form-data.js'
import { requireUploadFile } from '../../../lib/upload/file-upload-options.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

const REVISE_DESCRIPTION =
  'Only PDF files are allowed. The new letter replaces the one on file. FET members agree or disagree again, and the letter has to be shared again for new responses.'

// Uploading here replaces the FET letter on file, the same as replacing it from the letter step.
function ReviseLetterButton({ letter }) {
  const [isOpen, setIsOpen] = useState(false)
  const canRevise = letter.hasLetter && !letter.isLoading && canChangeLetterFiles(letter)

  function open() {
    letter.clearActionError()
    setIsOpen(true)
  }

  function close() {
    letter.clearActionError()
    setIsOpen(false)
  }

  async function handleAdd(payload) {
    await letter.uploadFile(requireUploadFile(payload, 'Choose a PDF file.'))
  }

  return (
    <>
      <button type="button" disabled={!canRevise} onClick={open} className={SECONDARY_BUTTON}>
        Upload Revised Letter
      </button>
      {letter.isAwaitingFeedback ? (
        <p className="text-xs text-gray-500">The letter can be revised once the candidate, chair, and dean have responded.</p>
      ) : null}
      {isOpen ? (
        <FileUploadModal
          title="Upload revised letter"
          description={REVISE_DESCRIPTION}
          allowedTypes={LETTER_ALLOWED_TYPES}
          onClose={close}
          onAdd={handleAdd}
        />
      ) : null}
    </>
  )
}

export default ReviseLetterButton
