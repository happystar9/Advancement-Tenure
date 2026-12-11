# Epics — Practicum A&T

##### Each epic covers UI, data/API, and security for that role slice end-to-end from a macro perspective. Look at /actors for more information on specific roles and responsibilities.

## Index

- [Epic 1: Faculty & Dossier](#faculty--dossier)
- [Epic 2: FET](#fet)
- [Epic 3: Admin](#admin)
- [Epic 4: Dean](#dean)
- [Epic 5: Dept. Chair](#dept-chair)
- [Epic 6: Production Handoff](#production-handoff)
- Nice to have: [Epic 7: A&T, Provost, President & Board of Trustees](#at-provost-president--board-of-trustees), [Notifications](#notifications)

---

# Required to have

---

## Faculty & Dossier

Build the full Faculty experience including their dashboard, dossier management, and document handling.

- **Faculty Dashboard** — progress bar showing current and next review stage (condensed), link to past dossiers
- **Dossier** — faculty can add/upload items to their dossier (PDFs, DOCs, and other documents)
- **Letters of Recommendation** — faculty can view letters up to the FET chair letter; cannot see FET course evaluations
- **Response flow** — faculty can submit a rebuttal to the FET chair letter within a time limit
- **CRUD API** — faculty profile, dossier items, rebuttal submission
- **Database schema** — users, dossiers, documents, letters, rebuttals
- **Mock data** — representative faculty records and dossiers
- **RBAC** — faculty role permissions enforced across all routes and UI
- **Login Page** — Snow account sign-in through OIDC
- **Auth** — session management and route protection

---



## FET

Build the FET team experience for reviewing faculty dossiers and submitting course evaluations.

- **FET Dashboard** — dossier view with direct link, due date prominent
- **Course Observations** — upload course observation documents per faculty member
- **Dossier review** — FET members can browse and review faculty dossier contents
- **FET Chair Letter** — write/upload FET chair letter; ability to revise after faculty rebuttal
- **Response handling** — candidate, chair, and dean respond to the shared letter; submitted responses are versioned, never overwritten; see [Review deadlines](docs/review-deadlines.md) for the response window
- **CRUD API** — FET team members, course observations, FET chair letter
- **RBAC** — FET role permissions, FET chair vs. member distinction

---

## Admin

Build the Admin role with full system access and audit logging.

- **Admin Dashboard** — full CRUD access to all entities (faculty/staff, FET teams, dossiers, letters)
- **Masquerade** — admin can act as any role for support and testing
- **Audit Log Page** — raw log view with filters (user, role, date range, action type), year-over-year view; standard logging for Faculty, Dean, Chair, FET
- **RBAC** — admin permissions enforced
- **Save MOUs/LOAs** — have ability to upload MOUs/LOAs to dossier. Have some auto-populate button to add to everyone's dossiers. Maybe quick button to attach MOU/LOA to a person (no need to go into dossier to update it)
- **Dossiers Needing Approval** — after candidate submits dossier, admin approves and forwards to FET
- **Faculty needing FET** — list all faculty upcoming for reveiw that do not have a FET assigned
- **FET Progress** — list all current FET teams and their progress. Allow click in to see specific FET team details. Show how many people are in each step (10 in course observations, 5 in comp review, etc...) Highlight FET teams that are behind where they should be.
- **View all Faculty** — see list of all faculty, be able to click in and edit information when necessary

---


## Dean

Build the Dean experience for managing faculty reviews and assembling FET teams.

- **Dean Dashboard** — list of faculty needing a FET review, review status at a glance
- **FET Team Assignment** — Dean assigns FET team members to a faculty review
- **See Faculty** — up for Advancement or Review (Interim review and Tenure review)
- **Letters of Recommendation** — Dean writes/uploads response to the FET letter of recommendation
- **RBAC** — Dean role permissions enforced

---



## Dept. Chair

Build the Department Chair experience for letter writing and review kickback.

- **Chair Dashboard** — see tasks needing attention
- **Letters of Recommendation** — Chair writes/uploads response to FET letter of recommendation
- **RBAC** — Chair role permissions enforced

---



## Production Handoff

**Timeline: Nov 18 – Dec 02**

Coordinate with IT to connect real data sources, finalize authentication, and deploy to production.

- **Snow Account SSO** — production redirect URIs for the OIDC client
- **Real data migration** — swap mock data for live institutional data
- **IT coordination** — production infrastructure, network policies, data agreements
- **Environment configuration** — production environment variables and secrets management
- **Deployment** — hand off to IT for hosting and ongoing maintenance

---



# Nice to have:



## A&T, Provost, President & Board of Trustees

Build the upper-tier approval and review roles

- **A&T Dashboard** — upcoming/new items highlighted, browse faculty dossiers, record a recommendation and interview synopsis; the admin then sends the packet to the Provost and President
- **Provost Dashboard** — view dossier, course observations, and all related documents; full document navigation; recommend or not recommend (the President gets the packet at the same time)
- **President Dashboard** — view dossier and decide; interim reviews stop here (do not reach BoT)
- **Board of Trustees** — no action in the app; the Board votes in a public meeting, and the approval is recorded automatically when Banner shows the new rank or tenure status
- **Access windows** — FET access ends 6 months after assignment (admin can grant 1 to 24 months) or when the packet reaches the Provost; access revoked when user leaves position
- **RBAC** — upper-tier role permissions, position-based access expiry
- **Audit logging** — full detailed logging of every action by A&T, Provost, President, and BoT; unauthorized access attempts flagged

## Notifications
- FET chair and members notified through email of new assignments and rebuttal submissions, and faculty of letter
- Chair notified through email of Letters of Recommendation awaiting their response

---

See [docs/out-of-scope.md](docs/out-of-scope.md) for planned features that were not built.
