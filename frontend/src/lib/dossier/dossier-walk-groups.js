import { countCategoryItems } from './count-category-items.js'

const ACTION_PLAN_LABEL = 'Action Plan for Faculty (Form E)'

const EDIT_GROUPS = [
  {
    id: 'profile',
    label: 'Profile',
    kind: 'upload',
    description: 'Upload your cover letter, current CV, and MOUs/LOAs. If you have additional documents to add, please upload them in the "Other" group.',
    labels: [
      'Cover letter',
      'Current curriculum vitae',
      'MOUs/LOAs',
    ],
  },
  {
    id: 'teaching',
    label: 'Teaching',
    kind: 'upload',
    description: 'Upload the actual syllabus you gave students for each course taught since your last review, and at least the last 3 years. One syllabus per course, not per section, and not the master syllabus. Also upload sample assignments, assessments, and any division or department materials. If you have additional documents to add, please upload them in the "Other" group.',
    labels: [
      'Syllabi — at least the last 3 years',
      'Sample assignments and assessments',
      'Division + department materials',
    ],
  },
  {
    id: 'development',
    label: 'Development',
    kind: 'upload',
    description: 'Upload any Faculty Development Plans, self-evaluations, or other documents that demonstrate your professional development. If you have additional documents to add, please upload them in the "Other" group.',
    labels: [
      'Faculty Development Plan (From the last 3 years)',
      'Self-evaluations (Forms A1 and A2)',
    ],
  },
  {
    id: 'service',
    label: 'Service',
    kind: 'upload',
    description: 'Upload materials that show your service to Snow College and your service to the community.',
    labels: ['Service to Snow', 'Service to the community'],
  },
  {
    id: 'other',
    label: 'Other',
    kind: 'upload',
    description: 'Please upload any other files or documents you would like to include in your dossier. Letters of support from faculty are encouraged.',
    labels: ['Letter of support from other faculty', 'Other'],
  },
]

const HELD_GROUP = {
  id: 'held-materials',
  label: 'Held for FET review',
  kind: 'readonly',
  description: 'Additional materials held for FET review.',
  labels: ['Additional AA materials'],
}

const PAST_REVIEW_GROUP = {
  id: 'past-reviews',
  label: 'Past reviews',
  kind: 'readonly',
  labels: [
    ACTION_PLAN_LABEL,
    'Annual Evaluations',
    'Comprehensive Review (Form D)',
    'FET recommendation letter',
    'FET letter of dissent',
    'Response letters',
  ],
}

const FET_GROUP = {
  id: 'respond-fet-lor',
  label: 'Respond to FET Letter of Recommendation',
  kind: 'readonly',
  notice: 'No FET assigned yet',
  waitingNotice: 'Waiting for the FET to write the letter. Please check again later.',
  description:
    'Write a response to the Faculty Evaluation Team recommendation within two weeks of receiving the draft letter, and send it to the FET lead.',
  labels: [],
}

const HOME_TILES = [
  {
    id: 'edit-dossier',
    label: 'Edit Dossier',
    kind: 'edit',
    description:
      'Keep your professional dossier current. Include your cover letter, curriculum vitae, MOUs/LOAs, faculty development plan, self-evaluations, syllabi for courses taught since your last review (at least the last 3 years), sample assignments, and any extra materials your division requires. Submit it for an advancement, tenure, or interim review.',
  },
  FET_GROUP,
  {
    id: 'final-review',
    label: 'Final Review',
    kind: 'admin',
    description:
      'Academic Affairs and the Advancement and Tenure Committee review the submitted dossier, the Faculty Evaluation Team recommendation, and any responses. The chief academic officer, president, and members of the Board of Trustees may also view the dossier.',
  },
]

const ACTION_PLAN_GROUP = {
  id: 'action-plan',
  label: 'Action Plan',
  kind: 'readonly',
  description:
    'Your Action Plan is on file. Your Division Dean, Department Chair, or Academic Affairs adds it, and you cannot upload or change it.',
  labels: [ACTION_PLAN_LABEL],
}

const CONTENT_GROUPS = [...EDIT_GROUPS, ACTION_PLAN_GROUP, FET_GROUP]

function labelSet(labels) {
  return new Set(labels ?? [])
}

function categoriesForGroup(group, categories) {
  const labels = group?.labels ?? []
  const wanted = labelSet(labels)
  const matched = (categories ?? []).filter(function matchLabel(category) {
    return wanted.has(category.name)
  })

  return matched.sort(function byLabelOrder(left, right) {
    return labels.indexOf(left.name) - labels.indexOf(right.name)
  })
}

function isUploadGroup(group) {
  return group?.kind === 'upload'
}

function isEnabledGroup(group) {
  return (
    group?.kind === 'upload' ||
    group?.kind === 'readonly' ||
    group?.kind === 'edit' ||
    group?.kind === 'admin' ||
    group?.kind === 'submit'
  )
}

function findContentGroup(groupId) {
  return (
    CONTENT_GROUPS.find(function matchGroup(group) {
      return group.id === groupId
    }) ?? null
  )
}

function developmentWithActionPlan(group) {
  if (group.id !== 'development') {
    return group
  }

  return {
    ...group,
    labels: [...group.labels, ACTION_PLAN_LABEL],
  }
}

function editGroupsFor(categories) {
  if (!hasActionPlanFiles(categories)) {
    return EDIT_GROUPS
  }

  return EDIT_GROUPS.map(developmentWithActionPlan)
}

function hasActionPlanFiles(categories) {
  const folder = (categories ?? []).find(function matchActionPlan(category) {
    return category.name === ACTION_PLAN_LABEL
  })

  return countCategoryItems(folder) > 0
}

export {
  ACTION_PLAN_GROUP,
  ACTION_PLAN_LABEL,
  CONTENT_GROUPS,
  EDIT_GROUPS,
  FET_GROUP,
  HOME_TILES,
  HELD_GROUP,
  PAST_REVIEW_GROUP,
  categoriesForGroup,
  editGroupsFor,
  findContentGroup,
  hasActionPlanFiles,
  isEnabledGroup,
  isUploadGroup,
}
