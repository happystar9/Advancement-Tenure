Here is a summary of the **To-Dos / Action Items** and the **Questions Asked and Their Answers** from the meeting:

---

### **1. To-Dos & Action Items**

#### **IT & Environment Setup:**

- **Laptop Configuration:** The students need their development laptops configured and approved by IT (installing **CrowdStrike** and **VPN**). Mason and Derek will assist with machine compliance and approval.
- **Repository & Deployment:**
  - Transfer the student Git repository over to IT.
  - Anthony (IT) will set up the target server, Kubernetes deployment, and CI/CD pipeline so builds can automatically deploy to the dev environment.
- **Data Integration:** 
  - IT will provide read-only access to faculty, department, and division organization data (via a nightly query/data refresh).



#### **Application & Feature Updates (Software Team):**

- **Dossier & Profile Design:**
  - Use plain faculty names (e.g., *Associate Professor, English*) instead of "Doctor," as faculty degree levels vary (Masters, Ed.S., Ed.D., Ph.D.).
  - Visually flag/highlight empty or missing required items in the dossier (e.g., bold or red text).
  - Make the **Pedagogical Statement** optional (under optional uploads) rather than a required field.
  - Consider adding a direct link or pre-filtered search to faculty teaching schedules via MySnow.
- **Permissions & Access Control:**
  - **Faculty Action Plans:** Must only be viewable by the Faculty Member (read-only), Department Chair, Division Dean, Provost, and President. **Hidden completely from FET and A&T committees.**
  - Provide an area for Chairs to upload supporting documentation (emails, notes) for Action Plans.
  - Ensure the candidate has access to view their course observation forms.
- **Review & Approval Workflows:**
  - Support live collaborative editing and individual sign-off/checkboxes for the FET Comprehensive Review form.
  - Implement workflow for FET recommendation letters: allow dissenting members to submit an alternate letter; allow faculty responses/rebuttals; allow the FET to submit an **addendum** (the original letter remains intact) with all FET members signing off.
  - Support simultaneous routing of completed FET packets to the Chair, Dean, and Candidate.
  - For the President's review stage, design an automated or streamlined approval process (e.g., auto-approval after a set window if no denial is issued) to minimize unnecessary clicks.



#### **Upcoming Meetings:**

- **Meeting with Amy Noblett:** 
  - Scheduled for **Wednesday the 30th at 3:00 PM** (likely in the Heritage Room/Administrative building).
  - The team needs to have an improved, clean demo ready to present to Amy for detailed validation of A&T workflow rules.

---



### **2. Questions Asked & Answers Provided**


| #      | Question                                                                               | Answer                                                                                                                                                                                                                                                                                          |
| ------ | -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1**  | **How should faculty names/titles be populated (e.g., "Doctor")?**                     | Just use their **full name and academic rank** (e.g., Associate Professor of English). Not all faculty have doctorates; some have Ed.D., Ed.S., or Master's degrees.                                                                                                                            |
| **2**  | **How should missing/empty dossier sections appear?**                                  | Empty sections must be **flagged, bolded, or highlighted in red** so faculty and reviewers immediately notice missing items.                                                                                                                                                                    |
| **3**  | **Is the Pedagogical Statement still required in the dossier?**                        | **No, it is no longer required** due to legislative concerns over DEI statements, though faculty may still upload it as an optional document.                                                                                                                                                   |
| **4**  | **Who has permission to see a Faculty Action Plan?**                                   | Visible only to the **Faculty member (read-only), Department Chair, Division Dean, Provost, and President**. It is **strictly hidden from the FET and A&T committee**.                                                                                                                          |
| **5**  | **Can faculty edit their own Action Plan in the system?**                              | **No.** Faculty have strictly read-only access to view it.                                                                                                                                                                                                                                      |
| **6**  | **Does the faculty member see the course observations completed by the FET?**          | **Yes**, faculty are allowed to see their course observation forms.                                                                                                                                                                                                                             |
| **7**  | **Can FET members who disagree submit their own recommendation letter?**               | **Yes.** If an FET member dissents, they have the option to submit their own alternative letter alongside the lead's letter.                                                                                                                                                                    |
| **8**  | **If a candidate responds/rebuttals the FET letter, does the FET replace the letter?** | **No.** The original letter stands. The FET can only append an **addendum**, which all FET members must sign off on.                                                                                                                                                                            |
| **9**  | **Do FET members sign the Comprehensive Review form as well as the letter?**           | **Yes.** Reviewers acknowledge/sign off on the Comprehensive Review form separately from signing the formal recommendation letter.                                                                                                                                                              |
| **10** | **In what order is the FET recommendation packet routed?**                             | Typically routed to the **Chair, Dean, and Faculty candidate simultaneously (all three at once)**.                                                                                                                                                                                              |
| **11** | **Should chairs be able to attach supporting documentation to Action Plans?**          | **Yes.** Having a place in the system to upload emails and documentation replaces keeping physical files in office filing cabinets.                                                                                                                                                             |
| **12** | **How should the President record approval decisions?**                                | The Provost officially presents advancements to the President. To respect executive time, an automated timeout/approval window (or batch acknowledgment) should be implemented rather than requiring one-by-one button clicks.                                                                  |
| **13** | **Are FET members required to observe all teaching modalities?**                       | **Yes.** If a professor teaches face-to-face, online, or hybrid, the FET members split up the modalities so that every modality is observed.                                                                                                                                                    |
| **14** | **How often does post-tenure review happen, and what is the committee composition?**   | Reviewed **every 5 years post-tenure** by a 3-person committee. At most, **only 1 member can be from the candidate's department**; the others must be from outside the department. It goes all the way to the President, but not the Board of Trustees (unless it includes a rank advancement). |
| **15** | **Who conducts annual reviews?**                                                       | • **Non-tenured / Adjuncts:** Reviewed annually by the **Department Chair** using the Comprehensive Review and at least one course observation. • **Tenured faculty:** Reviewed annually by the **Division Dean** (currently via an external Kuali form/link).                                  |


