const LEARN_RANK_ADVANCEMENT = {
  id: 'rank-advancement',
  title: 'Learn about Rank Advancement',
  summary: 'Faculty move through four ranks: Instructor, Assistant Professor, Associate Professor, and Professor.',
  source: 'Policy 410, section 6',
  sections: [
    {
      id: 'eligibility',
      heading: 'Requirements to be eligible',
      items: [
        {
          text: 'Starting rank: faculty hired with a terminal degree start as Assistant Professor. Everyone else starts as Instructor.',
          ref: '6.1.1',
        },
        {
          text: 'Instructor to Assistant Professor: request it with your interim tenure review. The criteria are the same as the interim review. You should normally reach Assistant Professor by the time tenure is awarded.',
          ref: '6.1.2',
        },
        {
          text: 'Assistant Professor to Associate Professor: more than ten semesters at the rank of Assistant Professor.',
          ref: '6.2.1',
        },
        {
          text: 'Associate Professor to Professor: 16 semesters as Associate Professor with a terminal degree, or 20 semesters without one, plus effective teaching and a sustained record of professional development and service.',
          ref: '6.3.1',
        },
        {
          text: 'You may apply once in any year you are eligible, and no more than twice in any four-year calendar period.',
          ref: '6.3.3',
        },
      ],
    },
    {
      id: 'steps',
      heading: 'Steps in the review',
      isOrdered: true,
      items: [
        {
          text: 'Decide when to apply. Instructor requests go with the interim review. Associate Professor requests can go with the final tenure review or on their own.',
          ref: '6.1.2, 6.2.1',
        },
        {
          text: 'Submit your dossier and letter of application to the CAO\'s office.',
          timing: 'With your tenure review, or 5:00 p.m., 2nd Friday of fall semester if applying on its own',
          ref: '6.1.2, 6.2.1, 6.3.2',
        },
        {
          text: 'Your FET reviews your dossier and recommends for or against advancement, following the final tenure review process.',
          timing: 'Shared by 5:00 p.m., 8th Friday',
          ref: '6.2.2, 5.4.4',
        },
        {
          text: 'You, your chair, and your dean may write notes of agreement or disagreement and submit added documentation or a rebuttal.',
          timing: 'By 5:00 p.m., 10th Friday',
          ref: '5.4.4',
        },
        {
          text: 'The FET sends its evaluation, your dossier, and all responses to the ATC.',
          timing: 'Within 30 days after the semester ends',
          ref: '5.4.5',
        },
        {
          text: 'The ATC reviews everything, may ask for more materials or interview you, and votes on a recommendation.',
          timing: 'Following semester',
          ref: '5.4.6',
        },
        {
          text: 'The CAO adds a recommendation and sends everything to the president, who decides whether to recommend you to the Board of Trustees.',
          ref: '6.1.2, 5.4.8',
        },
        { text: 'The Board of Trustees makes the final decision.', ref: '5.4.8' },
        {
          text: 'If the FET or ATC recommends against advancement, the ATC appoints someone to meet with you and explain why, confirmed in writing. You may withdraw your application at any time.',
          ref: '6.3.3',
        },
      ],
    },
    {
      id: 'needed',
      heading: 'What\'s needed for the review',
      items: [
        { text: 'Your full professional dossier (see Learn about Dossier).', ref: '4.1' },
        { text: 'A letter of application.', ref: '5.4.2' },
        {
          text: 'If you were previously denied advancement to Assistant Professor, your new dossier must address the concerns behind that denial.',
          ref: '6.1.2',
        },
      ],
    },
    {
      id: 'people',
      heading: 'Who is in the review',
      items: [
        {
          text: 'FET: recommends for or against advancement. See Learn about the FET for who can serve and how to object to a member.',
          ref: '6.3.3, 5.2.2',
        },
        { text: 'ATC: reviews the FET evaluation and votes on a recommendation.', ref: '6.1.2' },
        {
          text: 'CAO, president, and Board of Trustees: review the recommendations in that order. The Board makes the final decision.',
          ref: '6.1.2',
        },
        {
          text: 'If an ATC member, including the Chair, is a candidate, their dean appoints another tenured faculty member to review the dossier and vote in their place.',
          ref: '6.2.1, 6.3.2',
        },
        {
          text: 'If the Faculty Senate representative on the ATC is a candidate, the Faculty Senate president appoints a substitute.',
          ref: '6.2.1, 6.3.2',
        },
      ],
    },
  ],
}

export default LEARN_RANK_ADVANCEMENT
