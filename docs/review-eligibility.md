Here are the exact rules, timelines, and logic for **when someone is up for review**, synthesized directly from both the meeting discussion and the institutional policy:

---

### **1. The Review Schedule & Milestones**


| Review Type                                          | When It Occurs                                                                           | Mandatory or Optional? | What Determines Eligibility                                                         |
| ---------------------------------------------------- | ---------------------------------------------------------------------------------------- | ---------------------- | ----------------------------------------------------------------------------------- |
| **Interim Review**                                   | **4th semester** on the tenure clock                                                     | **Mandatory**          | Tenure-track, counted from the first fall on or after hire, minus any tenure reduction. |
| **Tenure Review**                                    | **10th semester** on the tenure clock                                                    | **Mandatory**          | Tenure-track, counted from the first fall on or after hire, minus any tenure reduction. |
| **Post-Tenure Review (not something we will cover)** | **Every 5 Years** (after achieving tenure)                                               | **Mandatory**          | Tenured status + 5 years since last comprehensive review.                           |
| **Advancement Only** (Rank Promotion)                | **Depends on rank** (see section 3)                                                      | **Optional**           | Time in rank. The faculty member decides whether to apply once eligible.            |


---



### **2. Rules That Govern When and How Reviews Happen**



#### **A. How Eligibility Is Determined (The "Clock")**

- **The Starting Anchor (Hire Date):** The review clock is calculated based on the faculty member's official start date in Banner/HR.
- **Mid-Year Hire Rule:** If a faculty member is hired mid-academic year (e.g., beginning in the Spring semester), their official evaluation and tenure timeline **does not start until the beginning of the next full academic year** (Fall).
- **Clock Stops / Exceptions:** Faculty can have their review clock paused or extended for extenuating circumstances.
- **Tenure Reduction:** An admin can enter a tenure reduction in years on the faculty member's tenure record sheet. Each year moves both the Interim and Tenure reviews two semesters earlier. If a reduction leaves no semester before Tenure, there is no Interim review.



#### **B. Mandatory vs. Voluntary Reviews**

- **Interim & Tenure Reviews are Contractual (Strict Deadlines):**
  - Faculty **cannot** opt out of, delay, or decline an Interim or Tenure review without an approved institutional clock extension.
  - If a faculty member fails to submit their dossier by the required deadline for an Interim or Tenure review, **their employment is terminated** (all this takes place outside our software). Deans and Chairs cannot simply "excuse" or waive this requirement.
- **Advancement (Rank Promotion) is 100% Opt-In:**
  - Unlike Tenure, rank promotion is **voluntary**.
  - A faculty member can choose **not** to apply for advancement (some stay Assistant or Associate indefinitely).
  - Eligible faculty can choose to combine Rank Advancement with their Interim or Tenure review, or apply for "Advancement Only" once their rank's time-in-rank rule makes them eligible (see section 3).
  - If Rank Advancement is denied, there is **no mandatory waiting/blackout period**—they can choose to apply again the very next year.



#### **C. Administrative Scheduling & "Living in the Future"**

- Administrative tracking operates **1 to 2 years in advance**:
  - For someone up for tenure effective in **Fall 2027**:
    - Their dossier is turned in during **Fall 2026**?
    - The FET review and classroom observations occur in **Spring 2027**.
    - The committee and presidential sign-offs finalize so tenure begins in **Fall 2027**.
  - Deans and administrators need to see lists of candidates **at least one full academic year ahead** so the Dean can assemble the FET teams in the Spring prior to the review year.

---



### **3. Logic Rules for the Software / Automated Dashboard**

If you are writing the query/logic to determine who appears on the "Up for Review" dashboard:

This is what the app does today (`backend/app/lib/people/review_clock.py`, `backend/app/lib/people/review_schedule.py`, `backend/app/lib/table/review_eligibility.py`, and `backend/app/lib/people/advancement_eligibility.py`):

1. **Count Semesters on the Tenure Clock:** Semester 1 is the first fall on or after the hire date, so a spring hire waits for the next fall. Each year of tenure reduction moves the reviews two semesters earlier.
2. **If Status == "Tenure-Track":**
  - From the start of **semester 4** until Tenure is due: flag for **Interim Review** (unless they already have one).
  - From the start of **semester 10**: flag for **Tenure Review**.
3. **If Status == "Tenured":**
  - Post-Tenure Review is not covered by the app.
4. **Advancement Flag (by rank):**
  - Every rank counts from the last rank awarded date (the rank start date), or the hire date when there is none.
  - **Instructor:** the 4th semester in rank.
  - **Assistant Professor:** the 10th semester in rank, or, if already tenured, the fall after 10 semesters in rank.
  - **Associate Professor:** the fall after 16 semesters in rank with a terminal degree, or 20 without.
  - **Professor:** no advancement.
  - The app flags that they *may be eligible*, but **the faculty member has to opt in** before an advancement review starts.
5. **Advancement Opt-In Window** (the landing page eligibility card and the opt-in, `backend/app/lib/people/advancement_eligibility.py`):
  - It uses the same advancement semester as the admin list and the scheduled due date (`advancement_semester` in `review_schedule.py`).
  - Opt-in **opens on the first day of the semester before the advancement semester**, so faculty have time to opt in before the review is scheduled. Only fall and spring count, so the semester before a fall is the spring of the same year, and the semester before a spring is the previous fall.
  - **Instructor:** opt-in closes when the advancement (interim) semester starts, since that review is too late to join. After that semester ends it is open again during each fall semester.
  - **Assistant and Associate Professor:** once open, opt-in stays open.
  - **Every rank:** at most one application per calendar year, and at most two in any rolling four-year period. Once someone has opted in, the card shows their application as waiting for a Faculty Evaluation Team.

