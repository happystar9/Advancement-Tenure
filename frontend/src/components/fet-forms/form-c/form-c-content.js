const CLASS_SNAPSHOT_INTRO =
  'This form should be used in the review of faculty teaching but could also be used as a tool for mentoring faculty at any stage in their career. This review provides a snapshot of a particular course; the Comprehensive Review focuses on the entire course.'

const CLASS_EVIDENCE_LABEL =
  'Moments from the class that meet or fail to meet these criteria:'

const ONLINE_EVIDENCE_LABEL = 'Evidence that the criterion is met:'

const SHARED_PROMPTS = {
  strengths: 'Based upon your observation, the instructor has specific strengths in the area of:',
  questions: 'What did you observe that you have questions about?',
  suggestions:
    'Based upon your observation, what suggestions do you make to the instructor and why?',
  additionalComments: 'Additional comments, recommendations, and overall impressions:',
}

export const FORM_C1 = {
  title: 'Course Observation Form (Face-to-Face)',
  intro: CLASS_SNAPSHOT_INTRO,
  headerVariant: 'class',
  evidenceLabel: CLASS_EVIDENCE_LABEL,
  criteria: [
    { number: '1', title: 'Class activities are aligned with course outcomes.' },
    {
      number: '2',
      title:
        'The students present are engaged and the atmosphere is one of mutual respect and learning',
    },
    {
      number: '3',
      title:
        'The class is well planned and presented (including materials, visuals, instructions)',
    },
    {
      number: '4',
      title:
        'The instructor communicates with students clearly and effectively in the classroom (addressing questions, presenting material)',
    },
  ],
  prompts: [
    { key: 'strengths', title: `5. ${SHARED_PROMPTS.strengths}` },
    { key: 'questions', title: `6. ${SHARED_PROMPTS.questions}` },
    { key: 'suggestions', title: `7. ${SHARED_PROMPTS.suggestions}` },
    { key: 'additionalComments', title: SHARED_PROMPTS.additionalComments },
  ],
}

export const FORM_C2 = {
  title: 'Course Observation Form (Online)',
  intro:
    'This rubric has been designed to aid in the ongoing evaluation of online courses and instructors. The feedback on this form should recognize instructor efforts to maintain high quality and rigor in their courses and provide thoughtful recommendations for improvement.',
  headerVariant: 'online',
  evidenceLabel: ONLINE_EVIDENCE_LABEL,
  criteria: [
    {
      number: '1',
      title:
        'Course is aligned to student learning outcomes from the master syllabus (e.g. outcomes stated in course syllabus and on signature assignments, assessment strategy clearly ties to outcomes)',
    },
    {
      number: '2A',
      title:
        'Instructor online presence and interactions (e.g. discussion forums, conferences, chat rooms, announcements, question and answer forum, online office hours, email) are appropriate for the needs and goals of the course',
    },
    {
      number: '2B',
      title:
        'Instructor creates a personalized environment for students in the online environment (e.g. short instructor bio, pictures, welcome videos). Also, if the course is based on a shared master course or department template created by another instructor, any personalized images of the previous instructor are replaced and any videos showing or voiced by the previous instructor are replaced, unless intended to be shared.',
    },
    {
      number: '3',
      title:
        'Course orientation and procedures are included and followed (including turnaround times for grading, feedback, etc.)',
    },
    {
      number: '4',
      title:
        'Course navigation is clear, logical, and consistent. One of the approved online home pages is used and leads to well-developed modules that are labeled and organized by themes, weeks, or chapter units.',
    },
    {
      number: '5',
      title:
        'Student responsibilities are clearly communicated to the students (e.g. course syllabus, assignment instructions, online chats, discussions, announcements, grading criteria)',
    },
    {
      number: '6',
      title:
        "Course includes a variety of learning activities and resources (i.e. the course isn't composed with only reading quizzes or only discussion boards) to promote active student learning and achieve course/student learning outcomes",
    },
    {
      number: '7',
      title:
        'College and department requirements are met (e.g. master syllabus, required assignments and exams, weekly student load, accessibility requirements)',
    },
  ],
  prompts: [{ key: 'additionalComments', title: SHARED_PROMPTS.additionalComments }],
}

export const FORM_C3 = {
  title: 'Course Observation Form (IVC)',
  intro:
    'This form should be used in the review of faculty teaching IVC courses but could also be used as a tool for mentoring faculty at any stage in their career. This review provides a snapshot of a particular course; the Comprehensive Review focuses on the entire course.',
  headerVariant: 'class',
  evidenceLabel: CLASS_EVIDENCE_LABEL,
  criteria: [
    {
      number: '1',
      title:
        'Outcomes for this specific class are clear and aligned with the outcomes for the entire course; outcomes for this specific class are met',
    },
    {
      number: '2',
      title:
        'The students present are engaged and the atmosphere is one of mutual respect and learning',
    },
    {
      number: '3',
      title:
        'The class is well planned and presented (including materials, visuals, instructions)',
    },
    {
      number: '4',
      title:
        'The instructor communicates with students clearly and effectively at each IVC location (addressing individual site questions, presenting material, meeting outcomes)',
    },
    {
      number: '5',
      title:
        'The instructor uses technology (SMART board, Cisco Webex, Canvas, document camera, or other such technology) in a way that is beneficial to class presentation',
    },
  ],
  prompts: [
    { key: 'strengths', title: `6. ${SHARED_PROMPTS.strengths}` },
    { key: 'questions', title: `7. ${SHARED_PROMPTS.questions}` },
    { key: 'suggestions', title: `8. ${SHARED_PROMPTS.suggestions}` },
    { key: 'additionalComments', title: SHARED_PROMPTS.additionalComments },
  ],
}
