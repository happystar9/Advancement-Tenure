"""Notifications to the faculty member under review. Each takes a review context from
load_review_context and returns a list of emails to queue."""

from app.lib.audit.request_actor import to_person_name
from app.lib.email.email_destinations import (
    CANDIDATE_DOSSIER,
    CANDIDATE_LETTER,
    CANDIDATE_TIMELINE,
    candidate_link,
)
from app.lib.email.email_queue import NOTIFICATION
from app.lib.email.email_words import make_email
from app.lib.email.review_context import fet_lead

def review_started(context):
    """C1: Academic Affairs opened the review."""
    dates = context["dates"]
    label = context["reviewType"]

    return [make_email(
        "C1", NOTIFICATION, context["candidate"], f"C1:review:{context['reviewId']}",
        f"Your {label} review has started",
        [
            f"Academic Affairs has opened your {label} review.",
            "Key dates:\n"
            f"- Dossier due: {dates['dossierDue']}\n"
            f"- FET letter shared with you by: {dates['letterDue']}\n"
            f"- Your written response due: {dates['responseDue']}",
            "Start by opening your dossier and making sure that you have filled out the required sections.",
            "If you have any questions, contact your Division Dean or Academic Affairs.",
        ],
        candidate_link("Open your dossier", CANDIDATE_DOSSIER),
        f"Your {label} review has started. Your dossier is due {dates['dossierDue']}.",
        context["reviewId"],
    )]


def dossier_returned(context, note, submitted_at):
    """C3: Academic Affairs returned the dossier with a note."""
    due = context["dates"]["dossierDue"]

    return [make_email(
        "C3", NOTIFICATION, context["candidate"], f"C3:review:{context['reviewId']}:{submitted_at}",
        "Your dossier needs changes",
        [
            "Academic Affairs reviewed your dossier and returned it for changes:",
            f'"{note}"' if note else None,
            f"Please make the changes and submit it again by {due}.",
        ],
        candidate_link("Open your dossier", CANDIDATE_DOSSIER),
        f"Academic Affairs returned your dossier for changes. Submit it again by {due}.",
        context["reviewId"],
    )]


def dossier_approved(context, submitted_at):
    """C4: Academic Affairs approved the dossier and shared it with the FET."""
    lead = fet_lead(context)
    lead_line = f" Your FET lead is {to_person_name(lead)}." if lead else ""

    return [make_email(
        "C4", NOTIFICATION, context["candidate"], f"C4:review:{context['reviewId']}:{submitted_at}",
        "Your dossier was approved",
        [
            "Academic Affairs approved your dossier and shared it with your Faculty Evaluation Team (FET)."
            + lead_line,
            f"Next, your FET will share its letter of recommendation with you by {context['dates']['letterDue']}.",
        ],
        candidate_link("See your review", CANDIDATE_TIMELINE),
        "Academic Affairs approved your dossier and shared it with your FET.",
        context["reviewId"],
    )]


def letter_shared(context):
    """C5: the FET shared its letter with the candidate, chair and dean."""
    due = context["dates"]["responseDue"]

    return [make_email(
        "C5", NOTIFICATION, context["candidate"], f"C5:review:{context['reviewId']}:{context['review']['lor_revised_at']}",
        "Your FET letter is ready",
        [
            "Your FET has shared its letter of recommendation, Comprehensive Review, and course observations "
            "with you, your department chair, and your division dean.",
            f"You can write a response by {due}. It goes to your FET lead and becomes part of your packet.",
        ],
        candidate_link("Read the letter and respond", CANDIDATE_LETTER),
        f"Your FET letter is ready. You can respond by {due}.",
        context["reviewId"],
    )]


def stage_changed(context, stage_key, stage_name):
    """C8: the review moved to the next stage. Says only the stage, never a decision."""
    label = context["reviewType"]

    return [make_email(
        "C8", NOTIFICATION, context["candidate"], f"C8:review:{context['reviewId']}:{stage_key}",
        f"Update on your {label} review",
        [f"Your {label} review has moved to the next stage: {stage_name}."],
        candidate_link("See where your review stands", CANDIDATE_TIMELINE),
        f"Your {label} review moved to the next stage: {stage_name}.",
        context["reviewId"],
    )]
