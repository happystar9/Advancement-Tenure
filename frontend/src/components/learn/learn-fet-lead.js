const LEARN_FET_LEAD = {
  id: 'fet-lead',
  title: 'Learn about FET Lead',
  summary: 'The FET Lead is the tenured faculty member who organizes the team, writes the letter from the team\'s input, and submits the final packet.',
  source: 'Policy 410, sections 2.6, 5.2, and 5.3',
  sections: [
    {
      id: 'role',
      heading: 'What the lead does',
      items: [
        {
          text: 'The dean appoints one tenured faculty member as the FET Lead. An Advancement and Tenure Committee member may serve on the team but may not be the Lead.',
          ref: '5.2.2',
        },
        {
          text: 'The lead organizes the team\'s review of the candidate\'s dossier against the evaluation criteria for teaching, professional development, and service.',
          ref: '5.3.3, 5.4.3',
        },
        {
          text: 'The lead writes the letter of recommendation from the team\'s input. Every member agrees or disagrees with the letter.',
          ref: '2.6, 5.2.2',
        },
        {
          text: 'The lead shares the evaluation with the candidate, the department chair, and the dean, then receives their written responses.',
          ref: '5.3.4',
        },
        {
          text: 'The lead may revise the evaluation after those responses, then submits one final packet to the Advancement and Tenure Committee.',
          ref: '5.3.5',
        },
      ],
    },
    {
      id: 'steps',
      heading: 'Steps the lead follows',
      isOrdered: true,
      items: [
        { text: 'Receive the dossier and meet with the team to divide the work.', ref: '5.3.3' },
        {
          text: 'Make sure each member completes at least one course observation, covering each modality the candidate teaches.',
          ref: '5.3.3',
        },
        {
          text: 'Complete the comprehensive review with the team, using evidence from the dossier and the observations.',
          ref: '5.3.3',
        },
        {
          text: 'Write the letter of recommendation from the team\'s input and collect each member\'s agree or disagree response.',
          timing: 'Before the evaluation is shared',
          ref: '5.3.4',
        },
        {
          text: 'Share the letter, the comprehensive review, and the course observations with the candidate, chair, and dean.',
          timing: '5:00 p.m., 8th Friday of the review semester',
          ref: '5.3.4',
        },
        {
          text: 'Read the written responses. Revise the evaluation if the feedback calls for it, and add an addendum when one is needed.',
          timing: 'Responses are due at 5:00 p.m. on the 10th Friday',
          ref: '5.3.4, 5.3.5',
        },
        {
          text: 'Submit the final packet: the signed letter, any separate dissent letter, the comprehensive review, the course observations, the response letters, and the dossier.',
          timing: 'Within 30 days after the review semester ends',
          ref: '5.3.5',
        },
      ],
    },
  ],
}

export default LEARN_FET_LEAD
