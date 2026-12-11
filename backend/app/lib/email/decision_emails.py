"""Notifications to the Provost (O2) and President (O3) when a packet reaches them, and to the
President when the Provost marks Do not recommend, or marks Recommend on a packet A&T did not
recommend. When A&T or the Provost did not recommend, nothing is filled in for them and the
email asks them to choose."""

from app.lib.email.email_destinations import ROLE_HOME, link
from app.lib.email.email_queue import NOTIFICATION
from app.lib.email.email_words import make_email
from app.lib.email.review_context import candidate_name

PROVOST_ROLE = "provost"
PRESIDENT_ROLE = "president"
CHOOSE = "Please open it in Faculty Reviews and choose Recommend or Do not recommend."


def _emails(code, people, role, context, key, subject, paragraph):
    return [
        make_email(
            code, NOTIFICATION, person, f"{code}:review:{context['reviewId']}:{key}", subject, [paragraph],
            link("Open your packets", role, ROLE_HOME), subject + ".", context["reviewId"],
        )
        for person in people
    ]


def packet_sent(provosts, presidents, context, event_key):
    """O2 and O3: an admin sent the packet to the Provost, which also gives it to the President."""
    candidate = candidate_name(context)
    label = context["reviewType"]
    is_recommended = context["review"]["at_recommend"] is True

    if is_recommended:
        subject = f"Packet sent to you: {candidate}"
        to_provost = f"The {label} packet for {candidate} was sent to you. It is marked as recommended unless you change it to not recommended."
        to_president = f"The {label} packet for {candidate} was forwarded to you. It is marked as approved unless you change it."
    else:
        subject = f"Your decision is needed: {candidate}"
        to_provost = (
            f"The {label} packet for {candidate} was sent to you. The A&T committee did not recommend it, "
            f"so it is not marked as recommended. {CHOOSE}"
        )
        to_president = (
            f"The {label} packet for {candidate} was forwarded to you. The A&T committee did not recommend it, "
            f"so it is not marked as approved. {CHOOSE}"
        )

    return [
        *_emails("O2", provosts, PROVOST_ROLE, context, event_key, subject, to_provost),
        *_emails("O3", presidents, PRESIDENT_ROLE, context, event_key, subject, to_president),
    ]


def provost_declined(presidents, context, event_key):
    """O3, third version: the Provost marked Do not recommend and the President has not chosen.
    When A&T did not recommend, the packet was never marked as approved, so it says so."""
    if context["review"]["pres_changed_at"] is not None:
        return []

    candidate = candidate_name(context)
    packet = f"the {context['reviewType']} packet for {candidate}"

    if context["review"]["at_recommend"] is True:
        paragraph = f"The Provost marked {packet} as Do not recommend, so it is no longer marked as approved. {CHOOSE}"
    else:
        paragraph = (
            f"The A&T committee did not recommend {packet}, and the Provost also marked it Do not recommend. "
            f"Your decision is still needed. {CHOOSE}"
        )

    return _emails(
        "O3", presidents, PRESIDENT_ROLE, context, f"provost-declined:{event_key}",
        f"Your decision is needed: {candidate}",
        paragraph,
    )


def provost_recommended(presidents, context, event_key):
    """O3, fourth version: A&T did not recommend, the Provost marked Recommend, and the President
    has not chosen. The President is still not marked as approving, so they still need to choose."""
    if context["review"]["at_recommend"] is True or context["review"]["pres_changed_at"] is not None:
        return []

    candidate = candidate_name(context)

    return _emails(
        "O3", presidents, PRESIDENT_ROLE, context, f"provost-recommended:{event_key}",
        f"Your decision is needed: {candidate}",
        f"The A&T committee did not recommend the {context['reviewType']} packet for {candidate}, but the Provost "
        f"marked it Recommend. Your decision is still needed. {CHOOSE}",
    )
