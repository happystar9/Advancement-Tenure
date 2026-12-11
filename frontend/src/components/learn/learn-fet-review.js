const LEARN_FET_REVIEW = {
  id: 'fet-review',
  title: 'Learn about a FET',
  summary: 'Your Faculty Evaluation Team (FET) is the group of faculty colleagues who evaluate you first in an interim, tenure, or rank advancement review.',
  source: 'Policy 410, sections 2.6 and 5.2',
  sections: [
    {
      id: 'role',
      heading: 'What the FET does',
      items: [
        {
          text: 'The FET is the first stage of the interim review, the final tenure review, and rank advancement. See those topics for the timeline of each.',
          ref: '5.2.2, 6.1.2, 6.2.2',
        },
        {
          text: 'It reviews your dossier against the evaluation criteria and may ask your chair or dean for input.',
          ref: '5.3.3, 5.4.3',
        },
        {
          text: 'It shares its evaluation with you, your chair, and your dean, considers your responses, and may revise its evaluation before sending it to the ATC.',
          ref: '5.3.4, 5.3.5',
        },
        { text: 'It recommends for or against tenure or rank advancement.', ref: '2.6' },
        { text: 'If the team is not unanimous, a dissenting member submits a separate letter explaining why.', ref: '5.2.2' },
        { text: 'An FET review replaces your annual review for that year.', ref: '5.1.1.5, 5.1.2.5' },
      ],
    },
    {
      id: 'members',
      heading: 'Who can serve',
      items: [
        { text: 'At least one member from your department (preferred) or school.', ref: '5.2.2' },
        { text: 'At least one member from outside your school.', ref: '5.2.2' },
        { text: 'Small departments may have all members from outside the department.', ref: '5.2.2' },
        {
          text: 'Members must have the expertise to fairly evaluate your teaching, professional development, and service.',
          ref: '5.2.2',
        },
        { text: 'The FET Lead must be a tenured faculty member.', ref: '5.2.2' },
        { text: 'ATC members may serve on an FET but may not be the Lead.', ref: '5.2.2' },
      ],
    },
    {
      id: 'forming',
      heading: 'How the FET is formed',
      isOrdered: true,
      items: [
        { text: 'Your dean organizes an FET for you.', ref: '5.2.2' },
        {
          text: 'The dean considers input from your department chair, your school\'s ATC representative, and you on who should serve.',
          ref: '5.2.2',
        },
        { text: 'The dean appoints one tenured member as the FET Lead.', ref: '5.2.2' },
        { text: 'The dean\'s decision on membership is final.', ref: '5.2.2' },
      ],
    },
    {
      id: 'objecting',
      heading: 'Objecting to a member',
      isOrdered: true,
      items: [
        {
          text: 'Send a written objection to the ATC Chair before the ATC review, explaining why you believe the member is biased.',
          ref: '5.2.2.1',
        },
        { text: 'For an FET member, the ATC Chair works with your dean and department chair.', ref: '5.2.2.1' },
        {
          text: 'For an ATC member, the ATC Chair calls a special ATC meeting to hear from you and the member, and the ATC advises the Chair.',
          ref: '5.2.2.1',
        },
        { text: 'The ATC Chair rules whether the member is recused and temporarily replaced.', ref: '5.2.2.1' },
        {
          text: 'If your objection is to the ATC Chair, the Faculty Senate representative receives it, calls the meeting, and rules.',
          ref: '5.2.2.1',
        },
      ],
    },
  ],
}

export default LEARN_FET_REVIEW
