const LEARN_TENURE_REVIEW = {
  id: 'tenure-review',
  title: 'Learn about Tenure Review',
  summary: 'The final tenure review decides whether you are granted tenure. It goes into greater depth than any earlier evaluation.',
  source: 'Policy 410, sections 3.5 to 3.8 and 5.4',
  sections: [
    {
      id: 'eligibility',
      heading: 'Requirements to be eligible',
      items: [
        {
          text: 'You are a tenure-track faculty member. The usual tenure consideration period is six years (twelve semesters).',
          ref: '3.5',
        },
        {
          text: 'You begin the final tenure review in your tenth semester, and the ATC considers it in your eleventh.',
          ref: '3.8.3',
        },
        { text: 'You must have taught at least one year as a faculty member at Snow College.', ref: '3.8.4' },
        {
          text: 'An approved reduction moves the review earlier. An extension, normally no more than one year, requires the president\'s written approval.',
          ref: '3.8.2, 3.8.4',
        },
        {
          text: 'Faculty switching from a non-tenure track may count up to three years of prior service if they had annual dean reviews, but must complete at least one pre-tenure review first.',
          ref: '3.8.5',
        },
        {
          text: 'Full-time administrative staff who held tenure at another accredited institution when hired may apply after one year of full-time employment.',
          ref: '3.8.6',
        },
        {
          text: 'You get one attempt. If you are not recommended for tenure, you will not be considered again, and the denial serves as notice of non-renewal.',
          ref: '3.8.3',
        },
      ],
    },
    {
      id: 'steps',
      heading: 'Steps in the review',
      isOrdered: true,
      items: [
        {
          text: 'Submit your dossier and letter of application to the CAO\'s office.',
          timing: '5:00 p.m., 2nd Friday of your 10th semester',
          ref: '5.4.2',
        },
        {
          text: 'The FET reviews your materials against the evaluation criteria and may ask your chair or dean for input.',
          ref: '5.4.3',
        },
        {
          text: 'The FET shares its evaluation with you, your chair, and your dean, with a recommendation for or against tenure.',
          timing: '5:00 p.m., 8th Friday of your 10th semester',
          ref: '5.4.4',
        },
        {
          text: 'You, your chair, and your dean write notes of agreement or disagreement, and may submit added documentation or a rebuttal. The FET may revise its evaluation.',
          timing: '5:00 p.m., 10th Friday',
          ref: '5.4.4',
        },
        {
          text: 'The FET submits its evaluation, your dossier, and all responses to the ATC. If the team is not unanimous, a dissenting member submits a separate letter.',
          timing: 'Within 30 days after your 10th semester ends',
          ref: '5.4.4, 5.4.5',
        },
        {
          text: 'The ATC reviews everything, may ask for more materials or interview you, your chair, or your dean, and votes to direct further review, recommend tenure, or recommend against tenure.',
          timing: 'Your 11th semester',
          ref: '5.4.6',
        },
        { text: 'The ATC forwards its recommendation and the FET evaluation to the CAO.', ref: '5.4.7' },
        {
          text: 'The CAO sends the FET evaluation, the ATC recommendation, and their own recommendation to the president, who may decline tenure or recommend you to the Board of Trustees.',
          ref: '5.4.8',
        },
        {
          text: 'The Board of Trustees makes the final decision and may interview you or others. The president reports the decision to you and the ATC in writing before your current contract ends.',
          ref: '5.4.8, 5.4.9',
        },
      ],
    },
    {
      id: 'needed',
      heading: 'What\'s needed for the review',
      items: [
        { text: 'Your full professional dossier (see Learn about Dossier).', ref: '5.4.2' },
        { text: 'A letter of application.', ref: '5.4.2' },
        {
          text: 'A compelling case for tenure built on effective teaching, professional development, service, and the long-term needs of Snow College.',
          ref: '5.4.1',
        },
        {
          text: 'If eligible, you may request advancement to Associate Professor as part of this review.',
          ref: '6.2.1',
        },
        { text: 'Any response, documentation, or rebuttal you want considered, submitted by the 10th Friday.', ref: '5.4.4' },
      ],
    },
    {
      id: 'people',
      heading: 'Who is in the review',
      items: [
        {
          text: 'Your FET evaluates you first and recommends for or against tenure. See Learn about the FET for who can serve and how to object to a member.',
          ref: '5.4.4',
        },
        {
          text: 'Your department chair and dean may give the FET input, write notes of agreement or disagreement, and submit added information.',
          ref: '5.4.3, 5.4.4',
        },
        { text: 'The ATC reviews the FET evaluation and makes a recommendation.', ref: '5.4.6' },
        { text: 'The CAO adds a separate recommendation.', ref: '5.4.8' },
        { text: 'The president decides whether to send a recommendation for tenure to the Board of Trustees.', ref: '5.4.8' },
        { text: 'The Board of Trustees makes the final decision on all awards of tenure.', ref: '5.4.8, 5.4.9' },
      ],
    },
  ],
}

export default LEARN_TENURE_REVIEW
