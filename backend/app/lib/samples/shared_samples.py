import asyncio
import logging

from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, candidate_clause
from app.lib.audit.record_audit import record_audit
from app.lib.docs.graph_items import item_view_link, item_web_url

SHARED_SAMPLES = {
    "dossier-cover-letter": {
        "name": "Sample - Cover letter",
        "path": "samples/CoverLetter2025.pdf",
        "category": "Cover letter",
    },
    "dossier-cv": {
        "name": "Sample - CV",
        "path": "samples/CV.pdf",
        "category": "Current curriculum vitae",
    },
    "dossier-cv-2": {
        "name": "Sample - CV 2",
        "path": "samples/CV2.pdf",
        "category": "Current curriculum vitae",
    },
    "dossier-faculty-development-plan": {
        "name": "Sample - Faculty development plan",
        "path": "samples/FacultyDevelopmentPlan.pdf",
        "category": "Faculty Development Plan (From the last 3 years)",
    },
    "dossier-faculty-development-plan-2": {
        "name": "Sample - Faculty development plan 2",
        "path": "samples/FacultyDevelopmentPlan2.pdf",
        "category": "Faculty Development Plan (From the last 3 years)",
    },
    "dossier-faculty-development-plan-form-b": {
        "name": "Faculty Development Plan (Form B)",
        "path": "samples/Faculty-Development-Plan(Form-B).pdf",
        "category": "Faculty Development Plan (From the last 3 years)",
    },
    "dossier-letter-of-application": {
        "name": "Sample - Letter of application",
        "path": "samples/LetterOfApplication.pdf",
        "category": "Letter of application",
    },
    "dossier-letter-of-application-2": {
        "name": "Sample - Letter of application 2",
        "path": "samples/LetterOfApplication2.pdf",
        "category": "Letter of application",
    },
    "dossier-letter-of-support": {
        "name": "Sample - Letter of support",
        "path": "samples/SupportLetter.pdf",
        "category": "Letter of support from other faculty",
    },
    "dossier-letter-of-support-tenure": {
        "name": "Sample - Letter of support for tenure",
        "path": "samples/SupportLetterforTenure.pdf",
        "category": "Letter of support from other faculty",
    },
    "dossier-self-evaluation": {
        "name": "Sample - Self-evaluation",
        "path": "samples/FacultySelfEvaluation.pdf",
        "category": "Self-evaluations (Forms A1 and A2)",
    },
    "dossier-self-evaluation-2": {
        "name": "Sample - Self-evaluation 2",
        "path": "samples/FacultySelfEvaluation2.pdf",
        "category": "Self-evaluations (Forms A1 and A2)",
    },
    "dossier-self-evaluation-3": {
        "name": "Sample - Self-evaluation 3",
        "path": "samples/FacultySelfEvaluation3.pdf",
        "category": "Self-evaluations (Forms A1 and A2)",
    },
    "dossier-self-evaluation-form-a1": {
        "name": "Self-Evaluation (Form A1)",
        "path": "samples/Faculty-Self-Evaluation(Form-A1).pdf",
        "category": "Self-evaluations (Forms A1 and A2)",
    },
    "dossier-self-evaluation-form-a2": {
        "name": "Self-Evaluation Online (Form A2)",
        "path": "samples/Faculty-Self-Evaluation-Online(Form-A2).pdf",
        "category": "Self-evaluations (Forms A1 and A2)",
    },
    "course-observation-1": {
        "name": "Sample course observation 1",
        "path": "samples/SampleCourseObservation1.pdf",
        "category": None,
    },
    "course-observation-2": {
        "name": "Sample course observation 2",
        "path": "samples/SampleCourseObservation2.pdf",
        "category": None,
    },
    "course-observation-3": {
        "name": "Sample course observation 3",
        "path": "samples/SampleCourseObservation3.pdf",
        "category": None,
    },
    "comprehensive-review-1": {
        "name": "Sample comprehensive review 1",
        "path": "samples/SampleComprehensiveReview1.pdf",
        "category": None,
    },
    "comprehensive-review-2": {
        "name": "Sample comprehensive review 2",
        "path": "samples/SampleComprehensiveReview2.pdf",
        "category": None,
    },
    "comprehensive-review-3": {
        "name": "Sample comprehensive review 3",
        "path": "samples/SampleComprehensiveReview3.pdf",
        "category": None,
    },
    "comprehensive-review-form": {
        "name": "Comprehensive Review (Form D)",
        "path": "samples/Comprehensive-Review(Form-D).pdf",
        "category": None,
    },
    "course-observation-form-c1": {
        "name": "Face-to-Face (Form C1)",
        "path": "samples/Course-Observation-Form-Face-To-Face(Form-C1).pdf",
        "category": None,
    },
    "course-observation-form-c2": {
        "name": "Online (Form C2)",
        "path": "samples/Course-Observation-Form-Online(Form-C2).pdf",
        "category": None,
    },
    "course-observation-form-c3": {
        "name": "IVC (Form C3)",
        "path": "samples/Course-Observation-Form-IVC(FormC3).pdf",
        "category": None,
    },
}


def find_shared_sample(sample_id):
    return SHARED_SAMPLES.get(str(sample_id or ""))


def is_dossier_sample(sample):
    return bool(sample) and sample["category"] is not None


def is_review_sample(sample):
    return bool(sample) and sample["category"] is None


def dossier_samples_for_category(category_label):
    return [
        {"id": sample_id, "name": sample["name"]}
        for sample_id, sample in SHARED_SAMPLES.items()
        if sample["category"] == category_label
    ]


logger = logging.getLogger("app")


async def sample_web_url(sample):
    try:
        return await asyncio.to_thread(_organization_link, sample["path"])
    except Exception:
        logger.exception("Could not open sample at %s", sample["path"])

        raise HttpError(404, "Sample not found")


def _organization_link(path):
    try:
        return item_view_link(path)
    except OSError:
        logger.warning("Could not make an organization link for %s, opening it directly", path)

        return item_web_url(path)


async def record_sample_view(req, sample, review=None, review_id=None):
    def summarize(who):
        return action_summary(
            who,
            f"viewed {sample['name']}",
            candidate_clause(who, review),
        )

    await record_audit(
        req,
        {
            "action": "view",
            "tableName": "review" if review_id else "sample",
            "rowId": review_id,
            "summary": summarize,
        },
    )
