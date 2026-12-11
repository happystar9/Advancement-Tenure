export const FORM_C_TYPES = [
  {
    id: 'c1',
    listLabel: 'In-person (C1)',
    buttonLabel: 'Fill Out In-Person (C1)',
    uploadLabel: 'In-Person (C1)',
  },
  {
    id: 'c2',
    listLabel: 'Online (C2)',
    buttonLabel: 'Fill Out Online (C2)',
    uploadLabel: 'Online (C2)',
  },
  {
    id: 'c3',
    listLabel: 'IVC (C3)',
    buttonLabel: 'Fill Out IVC (C3)',
    uploadLabel: 'IVC (C3)',
  },
]

export const FORM_C_TYPE_INFO =
  'C1 In-person: a snapshot of one live face-to-face class.\n\nC2 Online: a review of the whole online course (design, presence, Canvas), not one class hour.\n\nC3 IVC: a snapshot of one interactive video class, including each site and classroom technology.'

const FORM_C_TYPE_IDS = new Set(FORM_C_TYPES.map((item) => item.id))

function parseFormCType(value) {
  if (FORM_C_TYPE_IDS.has(value)) {
    return value
  }

  return 'c1'
}

function formCTypeLabel(value) {
  const id = parseFormCType(value)
  const match = FORM_C_TYPES.find((item) => item.id === id)

  return match?.listLabel || 'In-person (C1)'
}

export {
  formCTypeLabel,
  parseFormCType,
}
