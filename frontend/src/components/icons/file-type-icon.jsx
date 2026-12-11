import DocxFileIcon from './docx-file-icon.jsx'
import ExcelFileIcon from './excel-file-icon.jsx'
import FileIcon from './file-icon.jsx'
import ImageFileIcon from './image-file-icon.jsx'
import PptxFileIcon from './pptx-file-icon.jsx'

const IMAGE_TYPES = new Set(['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'])

function fileTypeKey(docType, name) {
  const fromType = String(docType || '').trim().toLowerCase()

  if (fromType) {
    return fromType
  }

  const parts = String(name || '').split('.')

  return parts.length > 1 ? parts.pop().toLowerCase() : ''
}

function FileTypeIcon({ docType, name, className }) {
  const key = fileTypeKey(docType, name)

  if (key === 'pdf' || key === 'docx') {
    return <DocxFileIcon className={className} />
  }

  if (IMAGE_TYPES.has(key)) {
    return <ImageFileIcon className={className} />
  }

  if (key === 'pptx') {
    return <PptxFileIcon className={className} />
  }

  if (key === 'xlsx' || key === 'xls') {
    return <ExcelFileIcon className={className} />
  }

  return <FileIcon className={className} />
}

export default FileTypeIcon
