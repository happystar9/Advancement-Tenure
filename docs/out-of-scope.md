# Out of scope

Features that were planned at some point in the project docs but are not in the codebase.

Sources: every version of `README.md` (the epics, then "Required to have" and "Nice to have"), the
deleted `docs/feature-list.md` and `docs/actors/admin.md`, the files in `docs/actors/`,
`docs/TODO.md`, `docs/important-things.md`, the meeting notes in `docs/notes/`, and
`docs/dossier-access-timeline.md`. Each item was checked against the current backend and frontend.

## Summary

| Area | Item | Status |
| --- | --- | --- |
| Action plans | Tracking Action Plan Progress, "Chair Concern" uploads, and visibility rules | Not built |
| Admin | Year-over-year audit log view | Not built |
| FET | Live collaborative editing of Form D | Not built |
| Integrations | MySnow embed, MySnow styling, and schedule link | Not built |
| Integrations | Student course evaluation summary view (the link exists) | Not built |
| Integrations | AI parsing of uploaded paper forms | Not built |
| Integrations | Leave, sabbatical, and tenure clock fields filled from Banner | Not built |

## Notifications

**Email notifications (built).** See `docs/who-emails-are-sent-to.md` for every email, what
triggers it, and who receives it.

- deans get DE1 when a faculty member with an upcoming review has no FET yet
- FET leads get L1 and L6 when the letter or packet is running late, and L5 when responses are
  missing after the response deadline
- faculty get C2 when their dossier is not submitted, and C6 when their letter response is due

## Faculty Action Plans

**Partly built.** What exists:

- A chair or dean can upload an "Action Plan for Faculty (Form E)" PDF for faculty in their own
  department or division, even after the dossier is locked.
- The "Action plans for faculty in a current review" table shows chairs and deans which of their
  faculty have a plan on file.
- A plan leaves the current dossier one year after it was uploaded. Past reviews still show it.

What is not built:

- Tracking and resolving a plan in the app (due dates, progress, marking it resolved). A plan is
  only a PDF file.
- Chairs and deans uploading supporting documentation (the "Chair Concern").
- The visibility rules: hidden from the FET and the A&T committee, with the admin
  deciding A&T visibility case by case. Today FET members can see action plans in the dossier.

## Admin

**Year-over-year audit view (not built).**
The audit log has Activity and Sign-In/Views tabs, a person search, Action and Area filters,
date presets (Today, Last 7 days, Last 30 days, All time), and a today/this-week summary. There is
no view that compares one year with another. In general the Audit Logs and activity monitoring could be built out more.

## FET

**Live collaborative editing of Form D (not built).** 
Currently each FET member can edit and save a draft of the Comprehensive Review (Form D). Each save replaces the draft. There is no live editing where members see each other's changes as they type. Individual sign-off is built as each member's agree or disagree.

## Integrations

**MySnow (not built).**

- embed the app as an "A&T" tab in MySnow
- match MySnow colors and layout
- link the FET to a pre-filtered view of the candidate's teaching schedule

**Student course evaluations (summary view not built).** The FET gets a link to the external
evaluation system. The summary view was never built.

**AI parsing of uploaded paper forms (not built).** Suggested as a possible feature in `docs/notes/notes.txt`:
read a scanned paper form and fill in the matching online form. Uploaded files are stored as they
are, and nothing pulls form answers out of them.

**Leave, sabbatical, and tenure clock fields from Banner (not built).** The fields exist on each
faculty member's tenure record sheet: leave and sabbatical dates, tenure clock eligibility year, and
tenure reduction. An admin enters them by hand. Banner does not send them.

## Other "Nice To Have" features
- Improve the training experience to be more intuitive. Some ideas include a tree structure for training, a guided wizard to do certain steps, and a re-wording of documents for clarity.
- Admin bulk adding MOUs/LOAs
- Admin having the ability to take a review from any step and push it back to any step. For example, taking a review from the A&T and pushing it back to Letter of Recommendation responses. 
- Faculty being able to add to their dossier (a new dossier?) even while they have a review ongoing
- in the Faculty's Dossier there's a button that lists "Courses Taught in the Past 3 Years". Having those courses link to the actual courses in canvas would be nice
- Add the official A&T document as a link in the training docs