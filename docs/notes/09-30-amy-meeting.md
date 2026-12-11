#### **Dossier & Profile Requirements / UI Updates**
* **Cover Letter / Letter of Application:**
  * Clarify in the UI that "Cover Letter" and "Letter of Application" are the same thing (label as `Cover Letter / Letter of Application`).
  * Add a tooltip/description explaining what belongs in this section.
  * Make this document **optional** for post-tenure reviews (required for regular reviews).
* **MOU / LOA (Memorandum of Understanding / Letter of Agreement):**
  * Update the label to `MOU / LOA` to accommodate newer HR naming conventions.
  * **Admin Upload / Auto-Population:** Implement the ability for administrators (or an automated pull via HR/Banner) to attach the MOU/LOA directly to a faculty member's profile so faculty don't have to locate/upload it themselves.
* **Syllabi Section:**
  * Clarify that syllabi should be submitted **per course, not per section** (e.g., teaching multiple sections of CS 1040 only requires one syllabus upload).
  * Explicitly note that faculty must upload the **actual syllabus distributed to students** (from Simple Syllabus or Canvas), **not** the master syllabus.
  * Keep the phrasing/requirement aligned with the policy language ("at least the last 3 years" / courses taught since the last review).
* **Annual Reviews & Course Observations:**
  * Ensure annual reviews are **read-only** for faculty (faculty cannot alter them).
  * Allow Department Chairs/Deans to directly upload completed annual reviews and observations so they automatically populate into the candidate's dossier.
  * Support an **"Other" upload folder** where faculty can upload additional voluntary peer reviews/observations (which are optional/supplemental).
* **Action Plans:**
  * Add a section/folder under the dossier for **Action Plans** (Policy 4.1.5).
  * Ensure that if an action plan is present, faculty have the ability to upload their documentation of improvement / response to the action plan.
* **Faculty Advancement:**
  * Add a mechanism allowing eligible faculty members to indicate/opt-in whether they wish to apply for rank advancement.

#### **Reviewer Visibility & Permissions**
* **FET (Faculty Evaluation Team) Permissions:**
  * Ensure the acronym is correctly displayed as **FET** (not "FET Team" or "F-E-T-T").
  * **Limit FET visibility:** FET members must **only** see reviews/materials dated **from the last review up to the present** (e.g., interim to tenure). They should **not** see older historical reviews prior to the interim review.
  * Provide separate views/flows for the **FET Lead** vs. **FET Member** (the lead has submission/upload duties; members review and sign off).
* **Digital Signatures & Approvals (FET):**
  * Implement digital sign-offs/approvals for the Comprehensive Review and Letter of Recommendation instead of collecting paper signatures.
  * FET members should be able to log in, review the documents, and click to approve/agree.
  * If an FET member **disagrees**, provide a text field or document upload option for them to submit their own dissenting opinion/minority report.
* **Addendums:**
  * Allow the FET Lead/Chair to submit an addendum or update the recommendation letter if revisions are made.
  * Keep the workflow flexible so edge cases can be handled administratively without locking users out.
* **Scope Control:**
  * **Post-Tenure Review Workflow:** Table/defer implementation of the Post-Tenure Review workflow for now. Keep current focus entirely on getting the **A&T (Advancement & Tenure) / FET** workflow complete before Thanksgiving.

#### **Administrative & Data Tracking Features**
* **Review Eligibility Tracking:**
  * Explore pulling a query from Banner/HR data to determine who is eligible for review based on hire date/years of service, giving Deans and Chairs an automated dashboard to see who is up for review.
* **Progress Tracking / Notifications:**
  * Build status tracking so administrators (Amy) and Deans can see where candidates are in the dossier process (e.g., not started, in progress, submitted) rather than having to manually track on spreadsheets or send repeated reminder emails.

#### **Immediate Next Steps for the SE Team**
* **Compile Policy Rules:** Draft a list of inferred workflow rules from the existing policy documents and send it offline to Amy and Danny to review and confirm.
* **Meeting Preparation:** Prepare a functional demo/progress review for the recurring Wednesday meeting.