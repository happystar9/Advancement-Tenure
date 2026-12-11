## Note to IT

We are building Snow’s faculty review app (annual, interim, tenure, advancement). This first query is for people, org placement, and term dates from Banner/HR. It is not a dump of every faculty profile field.

Please keep first name and last name separate. Rank is not the same as role, and role is not the same as review type:

- Rank: Instructor, Adjunct, Assistant Professor, Associate Professor, Professor
- Faculty office: Department Chair or Division Dean (a person can be faculty and also hold an office)
- Staff role: Academic Affairs admin, Provost, President, Board of Trustees, ATC if you track it
- Interim is a review type, not a rank. You do not need to send review history.

Names are not a join key. Please include Banner/employee ID and college email on every person. Limit the pull to active people unless you also send an employment status we can filter on.

If you can only run one query this round, the must-haves are employee ID, email, department, division, rank, hire date, tenure status, and current chair/dean appointments.

## SQL Query

### Faculty (one row per person)

- Banner / employee ID
- First name
- Last name
- College email
- Active / employment status
- Department
- Division
- Rank (Instructor, Adjunct, Assistant, Associate, Professor)
- Date they started this rank
- Hire date / employment start date
- First Fall that counts toward the review clock, if hired mid-year
- Tenure status (tenured or not)
- Track type (tenure-track, adjunct, professional/term, or however Banner stores it)
- Terminal degree (yes/no, or the degree Banner uses)
- Date tenure was awarded, if Banner has it
- Full-time / FTE, if available

### Current chair and dean appointments (separate from the faculty row)

- Banner / employee ID
- Office (Department Chair or Division Dean)
- Department overseen (chairs)
- Division overseen (deans)
- Appointment start date
- Appointment end date (null if current)

### Staff / administration

Same identity fields as faculty: Banner / employee ID, first name, last name, college email, active status, and role.

- Academic Affairs admin (Secretary of Academic Affairs)
- Provost
- President
- Board of Trustees contact, if you have one
- ATC members, if Banner/HR tracks that committee

### Org lookup

- Department-to-division map (department name/code and its parent division)

### Term calendar

Official Banner terms, not only the current semester:

- Term code
- Fall or Spring (summer does not count on the review clock)
- Term start date
- Term end date
- Academic year

### If available without extra work

- Leave / FMLA dates (leave does not count on the tenure clock)
- Sabbatical dates
- Approved tenure-clock extensions or reductions
- Track-change history (professional/term to tenure-track) and prior years that count

We do not need FET teams, dossiers, forms, or review packets from this query. Those live in our app.




## Waiting on IT for:
- Sharepoint access (From Ron Bradley)
- Keycloak confidential client for Snow sign-in (see `docs/notes/oidc-from-anthony.md`)




