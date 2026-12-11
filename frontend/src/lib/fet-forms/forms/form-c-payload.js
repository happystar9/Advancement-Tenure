import { todayIso } from '../../format-date.js'

const FORM_C_CRITERIA_COUNT = {
  c1: 4,
  c2: 8,
  c3: 5,
}
const FORM_C_REQUIRED_PROMPTS = {
  c1: ['strengths', 'questions', 'suggestions'],
  c2: [],
  c3: ['strengths', 'questions', 'suggestions'],
}
const FORM_C_PROMPT_LABELS = {
  strengths: 'Strengths field is required',
  questions: 'Questions field is required',
  suggestions: 'Suggestions field is required',
}
const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/

function asString(value) {
  return typeof value === 'string' ? value : ''
}

function parseFormType(value) {
  if (value === 'c2' || value === 'c3' || value === 'c1') {
    return value
  }

  return 'c1'
}

function emptyFormCCriterion() {
  return { moments: '', comments: '', rating: '' }
}

function emptyFormCPayload(options = {}) {
  const formType = parseFormType(options.formType)

  return {
    formType,
    facultyName: asString(options.facultyName),
    courseObserved: '',
    date: todayIso(),
    numberOfStudents: '',
    dayTimeRoom: '',
    criteria: Array.from(
      { length: FORM_C_CRITERIA_COUNT[formType] },
      emptyFormCCriterion,
    ),
    strengths: '',
    questions: '',
    suggestions: '',
    additionalComments: '',
  }
}

function normalizeFormCPayload(payload, options = {}) {
  const formType = parseFormType(payload?.formType || options.formType)
  const empty = emptyFormCPayload({ ...options, formType })

  if (!payload || typeof payload !== 'object') {
    return empty
  }

  return {
    ...empty,
    formType,
    facultyName: empty.facultyName || asString(payload.facultyName),
    courseObserved: asString(payload.courseObserved),
    date: ISO_DATE.test(asString(payload.date)) ? payload.date : empty.date,
    numberOfStudents: asString(payload.numberOfStudents),
    dayTimeRoom: asString(payload.dayTimeRoom),
    criteria: empty.criteria.map((item, index) => ({
      ...item,
      ...(payload.criteria?.[index] ?? {}),
      moments: asString(payload.criteria?.[index]?.moments),
      comments: asString(payload.criteria?.[index]?.comments),
      rating: asString(payload.criteria?.[index]?.rating),
    })),
    strengths: asString(payload.strengths),
    questions: asString(payload.questions),
    suggestions: asString(payload.suggestions),
    additionalComments: asString(payload.additionalComments),
  }
}

function isBlank(value) {
  return !asString(value).trim()
}

function requiredPromptKeys(payload) {
  return FORM_C_REQUIRED_PROMPTS[parseFormType(payload?.formType)]
}

function formCFieldWarnings(payload) {
  const promptKeys = requiredPromptKeys(payload)
  const prompts = {}

  promptKeys.forEach((key) => {
    prompts[key] = isBlank(payload[key])
  })

  return {
    courseObserved: isBlank(payload.courseObserved),
    ratings: payload.criteria.map((item) => item.rating === ''),
    moments: payload.criteria.map((item) => isBlank(item.moments)),
    prompts,
  }
}

function formCMissingFields(payload, criteria = []) {
  const warnings = formCFieldWarnings(payload)
  const missing = []

  if (warnings.courseObserved) {
    missing.push({ id: 'course-observed', label: 'Course observed field is required' })
  }

  warnings.ratings.forEach((isMissing, index) => {
    if (!isMissing) {
      return
    }

    const number = criteria[index]?.number ?? String(index + 1)

    missing.push({ id: `criterion-${index}`, label: `Rating ${number} is required` })
  })

  warnings.moments.forEach((isMissing, index) => {
    if (!isMissing) {
      return
    }

    const number = criteria[index]?.number ?? String(index + 1)

    missing.push({
      id: `criterion-${index}-evidence`,
      label: `Evidence ${number} is required`,
    })
  })

  requiredPromptKeys(payload).forEach((key) => {
    if (!warnings.prompts[key]) {
      return
    }

    missing.push({ id: `prompt-${key}`, label: FORM_C_PROMPT_LABELS[key] })
  })

  return missing
}

function formCSubmitError(payload) {
  const warnings = formCFieldWarnings(payload)
  const errors = []

  if (warnings.courseObserved) {
    errors.push('Course observed is required to submit')
  }

  if (warnings.ratings.some(Boolean)) {
    errors.push('All ratings are required to submit')
  }

  if (warnings.moments.some(Boolean)) {
    errors.push('Evidence is required for every criterion to submit')
  }

  if (Object.values(warnings.prompts).some(Boolean)) {
    errors.push('Strengths, questions, and suggestions are required to submit')
  }

  return errors.length > 0 ? errors.join('\n') : null
}

function isFormCMode(mode) {
  return mode === 'c1' || mode === 'c2' || mode === 'c3'
}

function observationFormType(record) {
  return parseFormType(record?.formType || record?.payload?.formType)
}

export {
  emptyFormCPayload,
  formCFieldWarnings,
  formCMissingFields,
  formCSubmitError,
  isFormCMode,
  normalizeFormCPayload,
  observationFormType,
}
