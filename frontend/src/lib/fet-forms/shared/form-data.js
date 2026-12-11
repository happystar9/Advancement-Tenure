export const FORM_ALLOWED_TYPES = ["pdf", "docx"];

export const LETTER_ALLOWED_TYPES = ["pdf"];

export const FORM_CONTENT = {
  observation: {
    eyebrow: "FORM C",
    title: "Course Observation",
    description:
      "Upload a completed Course Observation form for this faculty member.",
    fileLabel: "Course observation document",
    submitLabel: "Submit Observation",
  },
  review: {
    eyebrow: "FORM D",
    title: "Comprehensive Review",
    description:
      "Upload the completed Faculty Evaluation Team Comprehensive Review.",
    fileLabel: "Comprehensive review document",
    submitLabel: "Submit Review",
  },
};

export const FORM_TABS = [
  ["dossier", "Dossier"],
  ["observation", "Course Observations"],
  ["comprehensive", "Comprehensive Review"],
  ["letter", "Letter"],
  ["final", "Final Submit"],
];

export const REVIEW_SECTIONS = [
  {
    id: "teaching",
    title: "Teaching",
    items: [
      "Course expectations are clearly communicated (course syllabus, assignment instructions, discussions, grading criteria, Canvas setup)",
      "Course outcomes are clearly defined (in the classroom, the course design, examinations, and in the assignment scaffolding and design)",
      "Uses engaged teaching techniques (high impact practices, innovation, relevance, activities) and promotes inquiry through assignments (questioning, critical thinking, creative thinking, analytical thinking)",
      "Uses assessments as tools for improvement (formative feedback on papers, projects, assignments) and regularly refreshes and updates courses (including course textbooks, syllabi, assignments, and other materials)",
      "Course evaluations reflect quality instruction in all mediums (rigor, respect for students, supportive learning environment, timely and constructive feedback in face-to-face, online, IVC environments)",
    ],
  },
  {
    id: "professional-development",
    title: "Professional Development",
    items: [
      "Demonstrates Commitment to Lifelong Learning (keeps abreast of current trends in pedagogy and discipline development; engages with material in other disciplines to facilitate integrated learning opportunities)",
      "Uses Assessment and Review Materials as Faculty Development Tools (self-evaluations, course evaluations, dean and department chair reviews, course observations)",
      "Seeks opportunities for Professional Development and Uses Professional Development Opportunities to Improve Teaching",
    ],
  },
  {
    id: "service",
    title: "Service and Professionalism",
    items: [
      "Accepts and Performs Roles that Support Department, Division, and College Governance as Appropriate",
      "Fulfills Assessment Obligations at Course and Program Level",
      "Demonstrates Collegial Engagement (collaborates, mentors, and supports)",
      "Engaged in Recruitment and Retention Goals of Department, Division, and/or College",
    ],
  },
];
