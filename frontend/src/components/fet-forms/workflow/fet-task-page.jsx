import FetSectionLayout from "./fet-section-nav.jsx";
import FinalSubmitTask from "./final-submit-task.jsx";
import LetterPanel from "../letter/letter-panel.jsx";
import PrepareStepPage from "./prepare-step-page.jsx";
import { renderTask } from "./render-task.jsx";
import teamFormDue from "../../../lib/fet-forms/team-form-due.js";
import submittedObservationCount from "../../../lib/fet-forms/observation/submitted-observation-count.js";

const PACKET_INFO =
  "The FET lead submits one final packet to the Advancement and Tenure Committee. Included in the packet is the letter signed by all FET members (and any addendum), the completed Comprehensive Review (Form D), at least one submitted course observation, written responses from the candidate, chair, and dean, and the dossier. The Advancement and Tenure Committee reviews the packet.";

function formTaskTitle(activeTile) {
  if (activeTile === "observation") {
    return "Course observations";
  }

  return "";
}

function FetTaskPage({
  activeTile,
  facultyName,
  reviewType,
  roleName,
  viewerFacultyId,
  dossierPath,
  observationsPath,
  nextStepPath,
  reviewerName,
  team,
  observations,
  comprehensive,
  previewDoc,
}) {
  if (activeTile === "faculty" || activeTile === "prepare-comprehensive") {
    return (
      <PrepareStepPage
        activeTile={activeTile}
        team={team}
        dossierPath={dossierPath}
        observationsPath={observationsPath}
        nextStepPath={nextStepPath}
      />
    );
  }

  if (activeTile === "letter") {
    return (
      <LetterPanel
        reviewId={team ? String(team.reviewId) : ""}
        viewer={{ facultyId: viewerFacultyId, roleName }}
        facultyName={facultyName}
        dueDate={teamFormDue(team).date}
        isDueOverdue={teamFormDue(team).isOverdue}
        onViewFile={previewDoc}
        showTitle={false}
      />
    );
  }

  if (activeTile === "packet") {
    return (
      <FetSectionLayout hasDivider={false}>
        <FinalSubmitTask
          facultyName={facultyName}
          reviewId={team ? String(team.reviewId) : ''}
          viewer={{ facultyId: viewerFacultyId, roleName }}
          observationCount={submittedObservationCount(observations)}
          hasComprehensive={comprehensive?.record?.status === 'submitted' || comprehensive?.status === 'submitted'}
          allMembersAcknowledged={Boolean(
            comprehensive?.allMembersAcknowledged || comprehensive?.record?.allMembersAcknowledged,
          )}
          infoText={PACKET_INFO}
        />
      </FetSectionLayout>
    );
  }

  return (
    <FetSectionLayout contentTitle={formTaskTitle(activeTile)} hasDivider={false}>
      {renderTask({
        activeForm: activeTile,
        facultyName,
        reviewerName,
        viewerFacultyId,
        roleName,
        reviewType,
        team,
        observations,
        comprehensive,
        previewDoc,
        dueDate: teamFormDue(team).date,
        isDueOverdue: teamFormDue(team).isOverdue,
      })}
    </FetSectionLayout>
  );
}

export default FetTaskPage;
