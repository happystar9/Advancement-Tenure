// The dossier sections Academic Affairs uploads into for a faculty member.
const AA_UPLOAD_SECTIONS = {
  mou: {
    view: 'mou',
    path: 'mou',
    tableId: 'admin-needs-mou',
    switchLabel: 'MOUs/LOAs',
    description: 'Memorandum or letter of agreement',
    category: 'MOUs/LOAs',
    statusLabel: 'MOU/LOA',
    uploadLabel: 'Upload MOU/LOA',
    manageLabel: 'Manage MOU/LOA',
    // The MOU dialog takes files only: folders are refused, and there is no folder wording or allowed-types list.
    isFilesOnly: true,
    hasKey: 'hasMou',
    fileCountKey: 'mouFileCount',
    hasUploadedColumn: true,
  },
  // An Action Plan is never required, so a missing one reads "None" and one on file glows.
  actionPlan: {
    view: 'action-plan',
    path: 'action-plan',
    tableId: 'admin-action-plans',
    switchLabel: 'Action Plans',
    description: 'Follow-up plan after a review',
    category: 'Action Plan for Faculty (Form E)',
    statusLabel: 'Action plan',
    uploadLabel: 'Upload action plan',
    hasKey: 'hasActionPlan',
    isOptional: true,
  },
  annual: {
    view: 'annual-evaluations',
    path: 'annual-evaluations',
    tableId: 'admin-needs-annual-evaluation',
    switchLabel: 'Annual Evaluations',
    description: 'Yearly evaluation from the chair or dean',
    category: 'Annual Evaluations',
    statusLabel: 'Annual Evaluations',
    uploadLabel: 'Upload Annual Evaluations',
    hasKey: 'hasAnnualEvaluation',
  },
}

const AA_UPLOAD_VIEWS = Object.fromEntries(
  Object.values(AA_UPLOAD_SECTIONS).map((section) => [section.view, section]),
)

export { AA_UPLOAD_SECTIONS, AA_UPLOAD_VIEWS }
