import { countCategoryItems } from '../count-category-items.js'
import { annualReviewItems } from '../past-reviews/past-annual-reviews.js'
import { ACTION_PLAN_LABEL, hasActionPlanFiles } from '../dossier-walk-groups.js'

const ANNUAL_LABEL = 'Annual Evaluations'

const DISPLAY_NAMES = {
  'Cover letter': 'Letter of Application',
  'Self-evaluations (Forms A1 and A2)': 'Self-evaluations (In Person/IVC (Form A1) or Online (Form A2))',
  'Annual Evaluations': 'Annual Evaluations (Conducted by Division Dean or Department Chair)',
  Other: 'Additional Materials',
}

const EXPLORER_FOLDERS = [
  { label: 'Cover letter', isSingleFile: true },
  { label: 'Current curriculum vitae' },
  { label: 'MOUs/LOAs', emptyLabel: 'Academic Affairs has not added one yet' },
  { label: 'Syllabi — at least the last 3 years' },
  { label: 'Sample assignments and assessments' },
  { label: 'Faculty Development Plan (From the last 3 years)' },
  { label: 'Self-evaluations (Forms A1 and A2)' },
  { label: 'Student evaluations', hasEvaluationsLink: true },
  { label: 'Division + department materials' },
  { label: 'Service to Snow' },
  { label: 'Service to the community' },
  { label: ANNUAL_LABEL, emptyLabel: 'No reviews found' },
  { label: ACTION_PLAN_LABEL, onlyWhenFilled: true },
  { label: 'Additional AA materials', onlyWhenHeld: true },
  { label: 'Other' },
]

// The backend marks each category required or encouraged; everything else is shown read-only.
const EXPLORER_REQUIREMENTS = { required: 'required', encouraged: 'optional' }

function explorerRequirement(category) {
  return EXPLORER_REQUIREMENTS[category?.requirement] ?? 'readonly'
}

function displayNameFor(label) {
  return DISPLAY_NAMES[label] || label
}

function categoryNames(label) {
  if (label === ANNUAL_LABEL) {
    return [ANNUAL_LABEL, 'Annual Reviews', 'Annual evaluations']
  }

  return [label]
}

function categoryForLabel(label, categories) {
  const names = categoryNames(label)

  return (
    (categories ?? []).find(function matchName(category) {
      return names.includes(category.name)
    }) ?? { id: label, name: label, items: [], folders: [] }
  )
}

function withAnnualReviews(category, reviews) {
  const extras = annualReviewItems(reviews)

  if (!extras.length) {
    return category
  }

  return {
    ...category,
    items: [...extras, ...(category.items ?? [])],
  }
}

function explorerRows(categories, reviews, includeHeld = false) {
  return EXPLORER_FOLDERS.filter(function isVisible(folder) {
    if (!folder.onlyWhenFilled) {
      return !folder.onlyWhenHeld || includeHeld
    }

    return hasActionPlanFiles(categories)
  }).map(function toRow(folder) {
    const matched = categoryForLabel(folder.label, categories)
    const category = folder.label === ANNUAL_LABEL ? withAnnualReviews(matched, reviews) : matched

    return {
      ...folder,
      category,
      requirement: explorerRequirement(category),
      displayName: displayNameFor(folder.label),
      fileCount: countCategoryItems(category),
    }
  })
}

function rowCount(rows, requirement) {
  return rows.filter(function matches(row) {
    return row.requirement === requirement
  }).length
}

function filledCount(rows, requirement) {
  return rows.filter(function isFilled(row) {
    return row.requirement === requirement && row.fileCount > 0
  }).length
}

function percentOf(filled, total) {
  return total ? Math.round((filled / total) * 100) : 0
}

function explorerProgress(categories, reviews, includeHeld = false) {
  const rows = explorerRows(categories, reviews, includeHeld)
  const requiredFilled = filledCount(rows, 'required')
  const requiredTotal = rowCount(rows, 'required')

  return {
    rows,
    requiredFilled,
    requiredTotal,
    requiredPercent: percentOf(requiredFilled, requiredTotal),
    optionalFilled: filledCount(rows, 'optional'),
    optionalTotal: rowCount(rows, 'optional'),
  }
}

const READ_ONLY_UPLOAD_LABELS = ['MOUs/LOAs', ACTION_PLAN_LABEL]

function canUploadCategory(category, { allowedLabels } = {}) {
  if (READ_ONLY_UPLOAD_LABELS.includes(category.name)) {
    return false
  }

  if (category.id === category.name) {
    return false
  }

  return !allowedLabels || allowedLabels.includes(category.name)
}

const STUDENT_EVALUATIONS_URL =
  'https://prod.snow.edu/dbprod/pro_course_survey_portal?key=zc3795Z7259a64f15c4i39u1d13805kcj0oOdc3eb1e1751x74uQc04e3f91b3251z&uservalue=soiyK'

const READ_ONLY_ORDER = [ANNUAL_LABEL, 'MOUs/LOAs', ACTION_PLAN_LABEL]

function listedRows(categories, reviews, includeHeld) {
  return explorerRows(categories, reviews, includeHeld)
}

function uploadExplorerRows(categories, reviews, includeHeld = false) {
  return listedRows(categories, reviews, includeHeld).filter(function isUpload(row) {
    return row.requirement !== 'readonly' && !READ_ONLY_ORDER.includes(row.label)
  })
}

function readOnlyExplorerRows(categories, reviews, includeHeld = false) {
  const rows = listedRows(categories, reviews, includeHeld)
  const ordered = READ_ONLY_ORDER.map(function byLabel(label) {
    return rows.find(function sameLabel(row) {
      return row.label === label
    })
  }).filter(Boolean)
  const extras = rows.filter(function isOtherReadOnly(row) {
    return row.requirement === 'readonly' && !READ_ONLY_ORDER.includes(row.label)
  })

  return ordered.concat(extras)
}

export {
  STUDENT_EVALUATIONS_URL,
  canUploadCategory,
  displayNameFor,
  explorerProgress,
  explorerRows,
  readOnlyExplorerRows,
  uploadExplorerRows,
}
