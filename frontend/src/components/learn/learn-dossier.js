const LEARN_DOSSIER = {
  id: 'dossier',
  title: 'Learn about Dossier',
  summary: 'Your professional dossier is the record reviewers use to evaluate you for tenure and rank advancement.',
  source: 'Policy 410, sections 4.1, 4.2, and 8.2',
  sections: [
    {
      id: 'eligibility',
      heading: 'Requirements to be eligible',
      items: [
        { text: 'Every faculty member keeps a professional dossier at all times, not only in review years.', ref: '4.1' },
        {
          text: 'You submit an up-to-date copy to the Chief Academic Officer (CAO)\'s office whenever the Advancement and Tenure Committee (ATC) reviews you: interim tenure review, final tenure review, or rank advancement.',
          ref: '4.1.10',
        },
        {
          text: 'Missing a submission deadline forfeits the review. Interim and tenure candidates who miss it will be terminated unless the ATC finds mitigating circumstances.',
          ref: '8.2',
        },
      ],
    },
    {
      id: 'steps',
      heading: 'Steps in the review',
      isOrdered: true,
      items: [
        { text: 'Keep your dossier current throughout the year.', ref: '4.1' },
        {
          text: 'Add your self-evaluation describing how you met the teaching, professional development, and service criteria, and your progress on your Faculty Development Plan (FDP) and Action Plan for Faculty (APF), if you have one.',
          timing: 'Every year',
          ref: '4.1.6',
        },
        { text: 'Write a letter of application for the review.', ref: '5.3.2, 5.4.2' },
        {
          text: 'Submit your dossier and letter of application to the Chief Academic Officer (CAO)\'s office.',
          timing: '5:00 p.m., 2nd Friday of the review semester (4th semester for interim, 10th for final tenure, fall for rank advancement on its own)',
          ref: '5.3.2, 5.4.2, 6.2.1',
        },
        { text: 'Update any part of your dossier you think will help while the evaluation is underway.', ref: '4.1.10' },
        {
          text: 'Reviewers rate you as Exceeds, Meets, or Does Not Meet Expectations in teaching, professional development, and service and professionalism.',
          ref: '4.4.1',
        },
      ],
    },
    {
      id: 'needed',
      heading: 'What\'s needed for the review',
      items: [
        { text: 'Letter of application (cover letter) for the review.', ref: '5.3.2' },
        {
          text: 'Current curriculum vitae: education and certifications, courses taught or developed at Snow, responsibilities for which you received a credit-hour equivalent (CHE) or pay, unpaid service to the College, profession, or community, presentations, publications, creative works, and professional development. Note when you were paid.',
          ref: '4.1.1',
        },
        { text: 'Your most recent Memoranda of Understanding (MOUs) or Letters of Agreement (LOAs), plus older agreements.', ref: '4.1.2' },
        { text: 'Annual Evaluations.', ref: '4.1.3' },
        {
          text: 'Faculty Development Plan (FDP), approved by your chair and dean and signed by your ATC school representative.',
          ref: '4.1.4',
        },
        { text: 'Action Plan for Faculty (APF) and documentation of improvement, if one was created.', ref: '4.1.5' },
        { text: 'Current self-evaluations.', ref: '4.1.6' },
        {
          text: 'Syllabi as distributed to students for every course taught in the last three years. One per course, not per section. Online and hybrid versions are required even if you also teach the course face-to-face.',
          ref: '4.1.7',
        },
        {
          text: 'Sample assignments and assessments that give a full picture of the work in your courses. Evaluators may request all of them.',
          ref: '4.1.8',
        },
        { text: 'Any additional materials your school requires.', ref: '4.1.9' },
        {
          text: 'Reviewers may also consider past self-evaluations, FDPs, APFs, chair and dean evaluations, student evaluations, and classroom observation reports from your whole career.',
          ref: '4.2.1',
        },
        {
          text: 'Up to five letters per year from chairs, deans, colleagues, or community members about your service and professionalism.',
          ref: '4.2.2',
        },
      ],
    },
    {
      id: 'people',
      heading: 'Who is in the review',
      items: [
        { text: 'You own and maintain your dossier.', ref: '4.1' },
        {
          text: 'Your department chair conducts your annual evaluations while you are tenure-track. Your dean conducts them once you are tenured or serving as a chair.',
          ref: '4.1.3',
        },
        { text: 'Your chair and dean approve your FDP, and your ATC school representative signs it.', ref: '4.1.4' },
        { text: 'Your Faculty Evaluation Team (FET), department chair, dean, and the Advancement and Tenure Committee (ATC) may access your dossier to evaluate you.', ref: '4.1.10' },
        { text: 'The CAO, the president, and the Board of Trustees may also view it.', ref: '4.1.10' },
        { text: 'All review proceedings are confidential and are not shared with anyone outside the process.', ref: '3.4' },
      ],
    },
  ],
}

export default LEARN_DOSSIER
