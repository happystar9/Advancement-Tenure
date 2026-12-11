# Wording printed on form PDFs. Keep in step with the online forms in
# frontend/src/components/fet-forms/form-c-content.js and
# frontend/src/hooks/fet-forms/shared/form-data.js.

_CLASS_EVIDENCE_LABEL = "Moments from the class that meet or fail to meet these criteria:"
_ONLINE_EVIDENCE_LABEL = "Evidence that the criterion is met:"
_STRENGTHS = "Based upon your observation, the instructor has specific strengths in the area of:"
_QUESTIONS = "What did you observe that you have questions about?"
_SUGGESTIONS = "Based upon your observation, what suggestions do you make to the instructor and why?"
_ADDITIONAL = "Additional comments, recommendations, and overall impressions:"
_ENGAGED = "The students present are engaged and the atmosphere is one of mutual respect and learning"
_PLANNED = "The class is well planned and presented (including materials, visuals, instructions)"

FORM_C_CONTENT = {
    "c1": {
        "title": "Course Observation Form (Face-to-Face)",
        "label": "C1",
        "isClass": True,
        "evidenceLabel": _CLASS_EVIDENCE_LABEL,
        "criteria": [
            ("1", "Class activities are aligned with course outcomes."),
            ("2", _ENGAGED),
            ("3", _PLANNED),
            (
                "4",
                "The instructor communicates with students clearly and effectively in the classroom "
                "(addressing questions, presenting material)",
            ),
        ],
        "prompts": [
            ("strengths", f"5. {_STRENGTHS}"),
            ("questions", f"6. {_QUESTIONS}"),
            ("suggestions", f"7. {_SUGGESTIONS}"),
            ("additionalComments", _ADDITIONAL),
        ],
    },
    "c2": {
        "title": "Course Observation Form (Online)",
        "label": "C2",
        "isClass": False,
        "evidenceLabel": _ONLINE_EVIDENCE_LABEL,
        "criteria": [
            (
                "1",
                "Course is aligned to student learning outcomes from the master syllabus (e.g. outcomes "
                "stated in course syllabus and on signature assignments, assessment strategy clearly "
                "ties to outcomes)",
            ),
            (
                "2A",
                "Instructor online presence and interactions (e.g. discussion forums, conferences, chat "
                "rooms, announcements, question and answer forum, online office hours, email) are "
                "appropriate for the needs and goals of the course",
            ),
            (
                "2B",
                "Instructor creates a personalized environment for students in the online environment "
                "(e.g. short instructor bio, pictures, welcome videos). Also, if the course is based on "
                "a shared master course or department template created by another instructor, any "
                "personalized images of the previous instructor are replaced and any videos showing or "
                "voiced by the previous instructor are replaced, unless intended to be shared.",
            ),
            (
                "3",
                "Course orientation and procedures are included and followed (including turnaround "
                "times for grading, feedback, etc.)",
            ),
            (
                "4",
                "Course navigation is clear, logical, and consistent. One of the approved online home "
                "pages is used and leads to well-developed modules that are labeled and organized by "
                "themes, weeks, or chapter units.",
            ),
            (
                "5",
                "Student responsibilities are clearly communicated to the students (e.g. course "
                "syllabus, assignment instructions, online chats, discussions, announcements, grading "
                "criteria)",
            ),
            (
                "6",
                "Course includes a variety of learning activities and resources (i.e. the course isn't "
                "composed with only reading quizzes or only discussion boards) to promote active "
                "student learning and achieve course/student learning outcomes",
            ),
            (
                "7",
                "College and department requirements are met (e.g. master syllabus, required "
                "assignments and exams, weekly student load, accessibility requirements)",
            ),
        ],
        "prompts": [("additionalComments", _ADDITIONAL)],
    },
    "c3": {
        "title": "Course Observation Form (IVC)",
        "label": "C3",
        "isClass": True,
        "evidenceLabel": _CLASS_EVIDENCE_LABEL,
        "criteria": [
            (
                "1",
                "Outcomes for this specific class are clear and aligned with the outcomes for the entire "
                "course; outcomes for this specific class are met",
            ),
            ("2", _ENGAGED),
            ("3", _PLANNED),
            (
                "4",
                "The instructor communicates with students clearly and effectively at each IVC location "
                "(addressing individual site questions, presenting material, meeting outcomes)",
            ),
            (
                "5",
                "The instructor uses technology (SMART board, Cisco Webex, Canvas, document camera, or "
                "other such technology) in a way that is beneficial to class presentation",
            ),
        ],
        "prompts": [
            ("strengths", f"6. {_STRENGTHS}"),
            ("questions", f"7. {_QUESTIONS}"),
            ("suggestions", f"8. {_SUGGESTIONS}"),
            ("additionalComments", _ADDITIONAL),
        ],
    },
}

FORM_D_CONTENT = [
    {
        "id": "teaching",
        "title": "Teaching",
        "items": [
            "Course expectations are clearly communicated (course syllabus, assignment instructions, "
            "discussions, grading criteria, Canvas setup)",
            "Course outcomes are clearly defined (in the classroom, the course design, examinations, and "
            "in the assignment scaffolding and design)",
            "Uses engaged teaching techniques (high impact practices, innovation, relevance, activities) "
            "and promotes inquiry through assignments (questioning, critical thinking, creative thinking, "
            "analytical thinking)",
            "Uses assessments as tools for improvement (formative feedback on papers, projects, "
            "assignments) and regularly refreshes and updates courses (including course textbooks, "
            "syllabi, assignments, and other materials)",
            "Course evaluations reflect quality instruction in all mediums (rigor, respect for students, "
            "supportive learning environment, timely and constructive feedback in face-to-face, online, "
            "IVC environments)",
        ],
    },
    {
        "id": "professional-development",
        "title": "Professional Development",
        "items": [
            "Demonstrates Commitment to Lifelong Learning (keeps abreast of current trends in pedagogy and "
            "discipline development; engages with material in other disciplines to facilitate integrated "
            "learning opportunities)",
            "Uses Assessment and Review Materials as Faculty Development Tools (self-evaluations, course "
            "evaluations, dean and department chair reviews, course observations)",
            "Seeks opportunities for Professional Development and Uses Professional Development "
            "Opportunities to Improve Teaching",
        ],
    },
    {
        "id": "service",
        "title": "Service and Professionalism",
        "items": [
            "Accepts and Performs Roles that Support Department, Division, and College Governance as "
            "Appropriate",
            "Fulfills Assessment Obligations at Course and Program Level",
            "Demonstrates Collegial Engagement (collaborates, mentors, and supports)",
            "Engaged in Recruitment and Retention Goals of Department, Division, and/or College",
        ],
    },
]
