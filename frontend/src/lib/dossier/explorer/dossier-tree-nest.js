import {
  OBSERVATION_CATEGORY_HIGHLIGHT,
  OBSERVATION_CATEGORY_HOVER,
} from '../observation-prepare.js'

const INDENT_BASE = 12

const INDENT_STEP = 22

const CHEVRON_CENTER = 7

const FOLDER_ICON_CLASS = 'mt-0.5 h-4 w-4 shrink-0 text-badger-700'

function folderIndent(depth) {
  return INDENT_BASE + depth * INDENT_STEP
}

function guideOffset(depth) {
  return folderIndent(depth) + CHEVRON_CENTER
}

function sampleFallback(samples, sample) {
  if (Array.isArray(samples) && samples.length > 0) {
    return samples
  }

  return sample ? [sample] : []
}

function folderSamples(folder, isNested) {
  if (isNested) {
    return []
  }

  return sampleFallback(folder.samples, folder.sample)
}

function summaryPadding(depth, isCompact, isNested) {
  if (depth || isNested || isCompact) {
    return 'py-1.5 pr-3'
  }

  return 'py-3 pr-4'
}

function dropLabel(path) {
  return `Drop to add to ${path.join(' / ')}`
}

function folderSummary(description, fileCount, fileCountLabel, nestedCount, emptyLabel) {
  if (fileCount === 0 && nestedCount === 0 && emptyLabel) {
    return emptyLabel
  }

  if (description) {
    return description
  }

  if (fileCount > 0) {
    return `Contains ${fileCountLabel}`
  }

  if (nestedCount > 0) {
    return 'Has subfolders'
  }

  return emptyLabel || 'Empty folder'
}

function headingSummary({ isUploading, uploadCount, fallback }) {
  if (uploadCount > 0) {
    return `Uploading ${uploadCount} ${uploadCount === 1 ? 'file' : 'files'}...`
  }

  if (isUploading) {
    return 'Reading dropped files...'
  }

  return fallback
}

function summaryStateClass(isHighlighted, isDragOver) {
  if (isDragOver) {
    return 'bg-orange-100'
  }

  if (isHighlighted) {
    return `${OBSERVATION_CATEGORY_HIGHLIGHT} ${OBSERVATION_CATEGORY_HOVER}`
  }

  return 'hover:bg-badger-50'
}

export {
  dropLabel,
  FOLDER_ICON_CLASS,
  folderIndent,
  folderSamples,
  folderSummary,
  guideOffset,
  headingSummary,
  sampleFallback,
  summaryPadding,
  summaryStateClass,
}
