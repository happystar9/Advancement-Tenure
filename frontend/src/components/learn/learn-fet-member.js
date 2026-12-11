const LEARN_FET_MEMBER = {
  id: 'fet-member',
  title: 'Learn about FET Member',
  summary: 'An FET member is a faculty colleague on the team who observes teaching, helps evaluate the dossier, and agrees with the comprehensive review and the letter.',
  source: 'Policy 410, sections 2.6, 5.2, and 5.3',
  sections: [
    {
      id: 'role',
      heading: 'What a member does',
      items: [
        {
          text: 'The dean appoints the members. At least one comes from the candidate\'s department or school, and at least one comes from outside the school.',
          ref: '5.2.2',
        },
        {
          text: 'A member needs the expertise to fairly evaluate teaching, professional development, and service. A member does not have to be tenured.',
          ref: '5.2.2',
        },
        {
          text: 'Each member reviews the dossier, observes at least one class, and helps complete the comprehensive review.',
          ref: '5.3.3',
        },
        {
          text: 'Each member agrees with the letter of recommendation. The team\'s work stays inside the team.',
          ref: '5.2.2, 5.3.4',
        },
      ],
    },
    {
      id: 'steps',
      heading: 'Steps a member follows',
      isOrdered: true,
      items: [
        { text: 'Meet with the team after the dossier arrives and take an assignment.', ref: '5.3.3' },
        {
          text: 'Review teaching, professional development, and service in the dossier, including student evaluations.',
          ref: '5.3.3',
        },
        {
          text: 'Observe at least one class and file a course observation. The team covers each modality the candidate teaches.',
          ref: '5.3.3',
        },
        { text: 'Help write the comprehensive review and the letter, then agree or disagree with both.', ref: '5.3.3, 5.3.4' },
        {
          text: 'Read the responses from the candidate, chair, and dean with the team before the final packet is submitted.',
          timing: 'Responses are due at 5:00 p.m. on the 10th Friday',
          ref: '5.3.4',
        },
      ],
    },
    {
      id: 'dissent',
      heading: 'When a member disagrees',
      items: [
        {
          text: 'A member who does not agree with the Comprehensive Review or the Letter of Recommendation may mark "Disagree" and write/upload a separate letter explaining why.',
          ref: '5.2.2',
        },
        { text: 'Disagreeing with the letter unlocks an option to upload a separate letter of dissent, which will be included in the FET packet sent to Academic Affairs.', ref: '5.2.2' },
        {
          text: 'The lead includes the separate letter in the packet sent to the Advancement and Tenure Committee.',
          ref: '5.3.5',
        },
      ],
    },
  ],
}

export default LEARN_FET_MEMBER
