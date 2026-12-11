import { COURSE_OBSERVATION_FORMS, COURSE_OBSERVATION_SAMPLES } from './review-sample-list.js'

function personName(value, fallback) {
  const name = String(value ?? '').trim()

  return name && name !== '—' ? name : fallback
}

function prepareObservationSteps(team) {
  const facultyName = personName(team?.faculty, 'the faculty member')
  const chairName = personName(team?.chair, 'the Department Chair')

  return [
    {
      text: 'Review the dossier. Some suggested categories to focus on are:',
      items: [
        'Syllabi for the last 3 years',
        'Sample assignments and assessments',
        'Faculty Development Plan',
        'Self-evaluations',
        'Student evaluations',
      ],
    },
    `You might consider reaching out to ${facultyName} to schedule your observation and ask what they would like you to notice.`,
    `You might consider reaching out to the department chair, ${chairName}, to see if there is anything you should keep in mind as you observe the course.`,
  ]
}

const PREPARE_OBSERVATION = {
  title: 'Prepare for Course Observations',
  summary:
    'A course observation (Form C) is a written record of a class you watch the candidate teach. Every FET member completes at least one, and together the team covers each modality the candidate teaches: face-to-face, online, or IVC.',
  steps: prepareObservationSteps,
  sampleLabel: 'View example Course Observation',
  sampleTitle: 'Course observation samples',
  samples: COURSE_OBSERVATION_SAMPLES,
  formLabel: 'Download Course Observation Form',
  forms: COURSE_OBSERVATION_FORMS,
  nextStep: { id: 'observation', label: 'Go to Course Observations' },
}

export default PREPARE_OBSERVATION
