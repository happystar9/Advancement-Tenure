const LEARN_INTERIM_REVIEW = {
  id: 'interim-review',
  title: 'Learn about Interim Review',
  summary: 'The interim tenure review checks, in depth, how you are progressing toward tenure partway through your tenure-track years.',
  source: 'Policy 410, sections 3.8, 5.3, and 6.1.2',
  sections: [
    {
      id: 'eligibility',
      heading: 'Requirements to be eligible',
      items: [
        { text: 'You are a tenure-track faculty member.', ref: '3.5' },
        {
          text: 'The review happens in your fourth semester of service, and the ATC reviews it in your fifth.',
          ref: '5.3.2, 5.3.6',
        },
        { text: 'If you were hired in spring, you follow the timeline for faculty who started the next fall.', ref: '3.8.1' },
        {
          text: 'An approved reduction of the tenure period moves this review earlier, but you still go through a full interim review.',
          ref: '3.8.4.1',
        },
        {
          text: 'Faculty who switch from a non-tenure track to tenure track must complete at least one pre-tenure review before applying for final tenure.',
          ref: '3.8.5',
        },
        {
          text: 'Instructors may request advancement to Assistant Professor as part of this review.',
          ref: '6.1.2',
        },
        { text: 'The interim review replaces your annual review for that year.', ref: '5.1.1.5' },
      ],
    },
    {
      id: 'steps',
      heading: 'Steps in the review',
      isOrdered: true,
      items: [
        {
          text: 'Submit your dossier and letter of application to the CAO\'s office.',
          timing: '5:00 p.m., 2nd Friday of your 4th semester',
          ref: '5.3.2',
        },
        {
          text: 'The FET reviews your materials against the evaluation criteria and may ask your chair or dean for input.',
          ref: '5.3.3',
        },
        {
          text: 'The FET shares its evaluation with you, your chair, and your dean. It may recommend dismissal if it believes you are not making adequate progress.',
          timing: '5:00 p.m., 8th Friday of your 4th semester',
          ref: '5.3.4',
        },
        {
          text: 'You, your chair, and your dean write notes of agreement or disagreement, and may send added documentation or a rebuttal to the FET Lead. The FET may revise its evaluation.',
          timing: '5:00 p.m., 10th Friday',
          ref: '5.3.4',
        },
        {
          text: 'The FET submits its evaluation, your dossier, and all responses to the ATC. If the team is not unanimous, a dissenting member submits a separate letter.',
          timing: 'Within 30 days after your 4th semester ends',
          ref: '5.3.5',
        },
        {
          text: 'The ATC reviews the FET evaluation, may ask for more materials or interview you, your chair, or your dean, and votes.',
          timing: 'Your 5th semester',
          ref: '5.3.6',
        },
        {
          text: 'The ATC may recommend continued tenure-track status, direct further review with a due date for a follow-up report, issue a letter of progress or concern, or recommend dismissal to the CAO and president.',
          ref: '5.3.6.1, 5.3.6.2, 5.3.6.3, 5.3.6.4',
        },
        {
          text: 'You are notified of the result. A letter of progress notes goals or areas to improve. A letter of concern names specific deficiencies and includes goals and remediation steps.',
          ref: '5.3.6.3, 5.3.6.5',
        },
      ],
    },
    {
      id: 'needed',
      heading: 'What\'s needed for the review',
      items: [
        { text: 'Your full professional dossier (see Learn about Dossier).', ref: '5.3.2' },
        { text: 'A letter of application.', ref: '5.3.2' },
        { text: 'If you are an Instructor, a request for advancement to Assistant Professor if you want one.', ref: '6.1.2' },
        { text: 'Any response, documentation, or rebuttal you want considered, sent to the FET Lead by the 10th Friday.', ref: '5.3.4' },
        {
          text: 'Evidence of your progress toward tenure in teaching, professional development, and service and professionalism.',
          ref: '5.3.1, 4.4',
        },
      ],
    },
    {
      id: 'people',
      heading: 'Who is in the review',
      items: [
        {
          text: 'Your FET evaluates you first. See Learn about the FET for who can serve and how to object to a member.',
          ref: '5.2.2',
        },
        {
          text: 'Your department chair and dean may give the FET input, write notes of agreement or disagreement, and submit added information.',
          ref: '5.3.3, 5.3.4',
        },
        { text: 'The ATC reviews the FET evaluation and votes on the outcome.', ref: '5.3.6' },
        { text: 'The CAO and president receive any ATC recommendation of dismissal.', ref: '5.3.6.4' },
      ],
    },
  ],
}

export default LEARN_INTERIM_REVIEW
