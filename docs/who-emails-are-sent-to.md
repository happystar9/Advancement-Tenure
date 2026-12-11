# Who Emails Are Sent To

Every email the app sends, what triggers it, and who receives it. The code (C1, F2, and so on) is the email code stored on each queued message in `email_message`.

There are two kinds of email:

- **Event emails** are queued the moment someone does something in the app. Each person gets these right away, or in their daily summary if they chose that on their notification settings.
- **Scheduled reminders** are worked out by the once-a-weekday run at the summary time, and are always delivered in the daily summary. Two emails from that run are sent like event emails instead (right away or in the summary, per the person's setting): L5 when the response window closes, and C10, the yearly advancement email.

Code lives in `backend/app/lib/email/`. Event emails are queued from `review_notifications.py` and `admin_emails.py`; reminders are queued from `reminder_run.py`.

## Sent when someone does something

Each event is in bold. The rows under it, with the event cell left blank, are the other emails that same event sends.

| Event | Code | Sent to |
|---|---|---|
| **FET team created for a review** | C1 | Candidate |
| | F1 | Each FET member (worded for lead or member) |
| | F2 | Each FET member, only if the dossier is already approved |
| **FET team changed (member added, or a member's lead/member role changed)** | F1 | The added member, or the member whose role changed |
| | F2 | The added member, only if the dossier is already approved |
| **Candidate submits a dossier that needs Academic Affairs approval** | A1 | Every admin |
| **Admin returns the dossier** | C3 | Candidate |
| **Admin approves the dossier** | C4 | Candidate |
| | F2 | Each FET member ("dossier is ready") |
| **Lead uploads the FET letter or a revised one** | F4 | Every FET member except the uploader |
| **Group Comprehensive Review submitted** | F5 | Every FET member except the submitter |
| **A member marks Disagree on the letter or the Comprehensive Review, uploads their own letter, or files their own Comprehensive Review** | L3 | FET lead (not sent if the lead is the one disagreeing) |
| **The last member finishes marking the letter and acknowledging the Comprehensive Review** | L2 | FET lead |
| **Lead shares the letter** | C5 | Candidate |
| | CD2 | Chair(s) and dean(s) |
| **Candidate, chair, or dean submits a response to the letter** | CD4 | Candidate, chairs, deans, and every FET member, except the person who responded |
| | L5 | FET lead, only when this is the third of three responses |
| **FET sends its packet to the A&T committee** | O1 | Every A&T committee member |
| | A3 | Every admin (record the committee's recommendation after it meets) |
| | C8 | Candidate ("now in A&T committee review") |
| **Admin records the A&T recommendation and sends the packet to the Provost** | C8 | Candidate ("now in Provost and President review") |
| | O2 | Provost(s) |
| | O3 | President(s) |
| **Provost marks Do not recommend, if the President hasn't chosen yet** | O3 | President(s) |
| **Provost marks Recommend on a packet A&T did not recommend, if the President hasn't chosen yet** | O3 | President(s) (still has to choose; nothing is marked approved for them) |

## Daily reminders (weekdays, in the daily summary)

The default timing is 14, 7, and 2 days before the due date, then on the due date. After that, an overdue reminder repeats every 7 days. These steps, the dean early warning, the FET agreement nudge, the FET access reminders, the DE1 days, and the Provost and President reminder spacing are adjustable on the Email Settings page. A few are fixed: L5 goes the first weekday after the response deadline, and A2 and A4 always go on Mondays.

Some reminders use only part of that timing:

- **C6** and **CD3** skip the 14-day step (7 and 2 days before, then the due date). C6 has no overdue reminders.
- **F6** uses only the 2-day step and the due date, plus the nudge, then repeats while overdue.
- **F7** uses its own days (14 and 2 days before the access window ends).
- **E1** and **E2** go to deans from 2 days before the due date and to admins from the due date, then repeat while overdue.

As in the event table, a row with a blank condition cell is another email sent for the same condition.

| Condition | Code | Sent to |
|---|---|---|
| **Dossier not submitted, approaching or past due** | C2 | Candidate |
| **Letter shared, candidate hasn't responded, response due soon (no overdue reminders)** | C6 | Candidate |
| **Letter shared, chair or dean hasn't responded, due soon or overdue** | CD3 | Each chair or dean who hasn't responded |
| **Course observation not submitted, approaching or past due** | F3 | FET members still missing their observation |
| **Letter agreement or Comprehensive Review acknowledgment still pending (nudge after 2 weekdays, then near the due date, then overdue repeats)** | F6 | Each member with something pending |
| **Member's FET access ends soon (14 and 2 days before), until the packet is sent to the Provost** | F7 | That member |
| **Letter not shared yet, approaching or past due** | L1 | FET lead |
| **Letter shared but packet not sent, approaching or past due** | L6 | FET lead |
| **First weekday after the response deadline, with fewer than 3 responses in** | L5 | FET lead |
| **Dossier not submitted** | E1 | Division dean(s), from 2 days before the due date |
| | E1 | Every admin, from the due date |
| **FET letter or final packet not done** | E2 | Division dean(s), from 2 days before the due date |
| | E2 | Every admin, from the due date |
| **Faculty with an upcoming review and no FET yet (60, 30, 14, and 7 days before the dossier is due, then overdue)** | DE1 | Dean of that division |
| **Mondays, when any dossiers are waiting for approval** | A2 | Every admin |
| **Mondays, when anything is overdue** | A4 | Every admin (one list, grouped by division) |
| **A packet is waiting on their choice (weekly)** | O4 | Provost(s) or President(s) |
| **Yearly on the advancement email date, only if both advancement dates are set** | C10 | Reviewed faculty who are eligible for advancement and haven't opted in |

## Notes

- **Deduplication:** each email has a key, so the same email is never queued twice for the same person. Someone who is both chair and dean gets one copy of CD2.
- **Sending off:** while sending is turned off, the worker marks every pending message as skipped once a minute. Skipped messages are never sent later.
- **Unmatched names:** chairs, deans, A&T members, Provost, and President are looked up from their roles and offices. If nobody holds a role, that email has no recipient and is quietly not sent. The same goes for the L emails when a review has no FET lead, and for anyone without an email address.

## Seeing emails locally

`docker compose up` starts Mailpit, a local mail catcher. Every email the backend sends locally
goes to Mailpit instead of a real inbox. Open `http://localhost:8025` to read them. Change the ports
with `MAILPIT_WEB_HOST_PORT` (web inbox, default 8025) and `MAILPIT_SMTP_HOST_PORT` (SMTP, default
1025) in `.env`.

## Email environment variables

All are optional locally. Blank values fall back to the defaults in `docker-compose.yml`.

| Variable | What it does | Local default |
|---|---|---|
| `SMTP_HOST` | Mail server the backend sends through | `mailpit` |
| `SMTP_PORT` | Port on that server | `1025` |
| `EMAIL_FROM` | From address on every email | `no-reply@facultyreviews.local` |
| `EMAIL_SENDING_ENABLED` | `true` sends email. Anything else turns sending off | `true` |
| `APP_BASE_URL` | Address people open the app at, used for the buttons in emails | `http://localhost:` plus the frontend port |

Sending is off when `EMAIL_SENDING_ENABLED` is not `true`, or when `SMTP_HOST` or `SMTP_PORT` is
missing. While sending is off, the email worker marks every pending message as skipped once a
minute. Skipped messages are never sent later, so turning sending back on only affects new emails.

## Settings pages

- **Email Notifications** (`/notification-settings`, in the sidebar for everyone): each person
  chooses whether notification emails arrive right away or wait for their weekday daily summary.
  The default is right away.
- **Email Settings** (admin only, `/home?view=email-settings`): Academic Affairs changes the
  reminder timing and dates for everyone, such as the daily summary time, the reminder steps before
  a Friday deadline, how often overdue reminders repeat, and the advancement email dates. The
  defaults are in `SETTING_DEFAULTS` in `backend/app/lib/email/email_settings.py`, and changes are
  saved in the `email_setting` table.
