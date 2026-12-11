## Fawcett Tasks

Research, answers, and materials he will bring back. "Built as" notes say what the app does today,
so Fawcett only needs to confirm or correct it.

- [x] Comprehensive list of Dossier categories (including other category)
  - Built as: 24 categories, including "Other", in `backend/db/migrations/20260101000001_reference_data.sql`.
- [x] Confirm whether the Pedagogical statement is still required
  - Built as: not required. There is no Pedagogical statement category.
- [x] Confirm whether "Dossier" includes reviews, action plans, and other files.
  - Built as: yes. The dossier has categories for Action Plans (Form E), Annual Evaluations, the Comprehensive Review (Form D), and the FET recommendation letter.
- [x] Confirm when/if faculty see a Course Observation: before it is submitted, with the FET letter, or not at all
  - Built as: Faculty see the course observations and comprehensive review with the FET letter.
- [x] Confirm whether a FET member who disagrees with the comprehensive review can submit their own letter or document (do they have to mark agree then?)
  - Built as: a member marks agree or disagree, and can upload a letter of dissent or their own additional comprehensive review.
- [x] Confirm whether FET signs a draft vs the final Letter of Recommendation
  - Built as: members agree to whichever version is uploaded. A new upload clears every agreement, and the letter cannot be shared until every member has responded.
- [x] Confirm Letter of Recommendation draft routing: send to everyone, or faculty first, then dean, then chair, or our current select options.
  - Built as: our current select options (candidate, department chair, dean).
- [x] Find out how much of the Faculty Action Plan should live in our system. (None, just pdf files, fill out/make custom form, etc...)
  - Built as: PDF files only (Form E), uploaded by the chair, dean, or admin.
- [x] Confirm whether the President marks yes in MySnow or elsewhere
  - Built as: the President decides in our app.
- [x] Confirm Comprehensive review needs FET member signatures (for pdf uploading)
  - Built as: no signatures on the PDF. Each member agrees or disagrees in the app.
- [x] Should we have A&T interview documentation in our system?
  - Built as: yes. A&T records an interview synopsis, either typed in or uploaded as a file under the "A&T interview synopsis" category.

New Questions
- [x] If a faculty member has classes in multiple mediums (online, in-person, etc.) does the FET team observe classes in each medium?
  - Built as: It is strongly encouraged to do a course observation for each modality/medium that a professor teaches in, but it is not enforced in our app.


---

## Practicum TODO

### Cross-cutting

- [ ] Add Fawcett to the repo so he can walk the clickable path with others
- [ ] Match MySnow colors and format (terms of design)
- [ ] Improve fake data names
- [ ] Make review counts realistic (about 15-25 people up for review / under review)
- [ ] Figure out queries that will get us the data correctly

### Faculty

- [x] Upload multiple files to Dossier at a time (show timestamp and uploaded by)
- [ ] Support Dossier materials: Cover Letter, CV, MOU, Faculty Development Plan, Self Evals, Sample Syllabi, Sample Assignments + Assessments, Division + Department Materials, plus an "Other" category (Plus any others that Fawcett gives us)
- [x] Let faculty respond to material before it goes to A&T: submit a response with a date timestamp
- [x] Allow faculty to upload a PDF of the Course Observation form from a fellow faculty member
- [x] My Profile needs to be renamed to My Dossier

### FET member

- [x] Allow upload of a PDF of the Comprehensive Form 
  - Signatures are not needed on the PDF. Each member agrees or disagrees in the app instead.
- [x] Digital agreement on the Letter of Recommendation: agree button plus date stamp 
  - The letter does not lock after the first agree. Uploading a new version clears every member's mark so they agree again on the new one. Marks lock once the letter is shared with the Dean/Chair/Candidate or the packet is submitted.
- [x] After FET Lead submits the LoR, FET team signs it
  - Members can only agree after the lead uploads the letter, and the lead is marked as agreed automatically.
- [x] Allow faculty to upload a PDF of the Course Observation form or fill it out online
- [ ] If one FET member cannot do an observation: allow it, but flag it
  - Partly done: the packet needs only one submitted observation, and the FET page shows which members have not submitted one. Left: an actual flag on the packet that a member did not observe.
- [ ] FET tries to observe one of each class the faculty teaches (support that as a goal in the UI)
  - Partly done: the observation form lets the member pick from the faculty member's current classes. Left: showing which classes have been observed and which have not.

### Department Chair

- [x] Faculty table columns: keep rank; rename tenure to "track" (professional, adjunct, etc.); define "last completed" more clearly; add a status column (in FET, in A&T, building Dossier, etc.) so the chair can see where someone is
  - Columns are now Rank, Track, Status, and "Last review".
- [x] Chair can create and track Faculty Action Plans
  - The chair uploads a Form E PDF, and the "Action plans for faculty in a current review" table shows who has one on file. Plans are not tracked or resolved in the app (see `docs/out-of-scope.md`).
- [x] Chair can upload documentation that faculty is or is not improving per the Faculty Action Plan ("Chair Concern")
  - The Chair can upload additional documentation and it will show up right next to the action plan in the dossier. 

### Division Dean

- [x] Same table update as department chair
- [x] Dean can create and track Faculty Action Plans
  - Same as the chair: Form E upload plus the action plans table.
- [x] Dean can upload documentation that faculty is or is not improving per the Faculty Action Plan
  - The Chair can upload additional documentation and it will show up right next to the action plan in the dossier. 
- [x] FET due date and review type: Dean puts due date in each semester (autopopulate)
  - The due date is required when creating a FET and fills in with the end of spring term.
- [x] FET members should be full-time faculty
- [x] Only the FET Lead must be tenured, everyone else should be full-time
- [x] Merge FET faculty search into one smoother flow (current two-popup search is clunky)
  - Each FET seat now has its own search box. The only popup left is the final confirmation.

### Board of Trustees

- [x] Do not show the BoT dashboard/table by default; show it on request (they will not want it 99% of the time)
  - Admins can grant Board of Trustees access. A Board member who signs in still gets a "Board" sidebar tab with a read-only Review Queue table.
- [x] Remove the approve/deny button (BoT votes in a public meeting; IT may update results from that meeting)
  - There is no Board button. The Board approval is recorded automatically when Banner shows the new rank or tenure status.

### Admin (Amy)

- [x] Walk through the admin page with Amy
- [x] Let admin create FET teams for the deans
- [x] Let admin upload anything for anyone (including a faculty member's current MOU into their Dossier)
  - Admins can edit any dossier, and have their own uploads for MOUs, annual evaluations, and action plans.
- [x] Way to change/fix tables if queries are wrong, without queries overwriting her fix
  - A field the admin edits is marked custom, and Banner no longer overwrites it. If Banner later sends a different value, it shows up as a Banner conflict for the admin to settle.
- [ ] May need a way to change all data in tables
  - Partly done: the admin can edit a faculty member's record sheet and settle Banner conflicts. There is no general way to edit any table.
- [x] In logs, show that admin created or did something even when masquerading as someone else
  - Entries made while masquerading record who was really acting and show a "Masquerading" label.
