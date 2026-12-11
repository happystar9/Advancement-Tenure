import WorkflowPath from "../../landing/workflow-path.jsx";
import { dossierStepCaption } from "../../../lib/fet-forms/dossier-step-caption.js";
import officeResponseChecks from "../../../lib/fet-forms/page/office-response-checks.js";
import fetStepDueDates, { doneStepsFrom } from "../../../lib/fet-forms/page/fet-step-due-dates.js";
import {
  formStatusLabel,
  observationCaption,
} from "../../../lib/fet-forms/shared/form-review-helpers.js";

// The step being opened says so while its preparation step saves.
function markOpening(step, openingId) {
  if (!openingId || step.id !== openingId) {
    return step;
  }

  return { ...step, caption: "Opening...", captionTone: "muted" };
}

function FetWorkflow({
  activeId = "",
  openingId = "",
  onSelect,
  currentStepId,
  workflow,
  observations,
  comprehensive,
  responses = [],
  responsePeople,
  isLead = false,
  team,
  renderDueEditor,
}) {
  const tones = currentStepId ? workflow?.tones ?? {} : {};

  const observationCaptionText = observationCaption(observations, team?.roster);
  // Only the lead sees who has finished each shared step.
  const memberChecks = isLead ? workflow?.memberChecks : null;
  const checks = {
    observation: memberChecks?.observation ?? [],
    comprehensive: memberChecks?.comprehensive ?? [],
    letter: memberChecks?.letter ?? [],
    packet: officeResponseChecks(responses, responsePeople),
  };

  const dues = fetStepDueDates(
    team?.deadlines,
    team?.dueExtensions,
    team?.isDossierDueExtended,
    doneStepsFrom(workflow?.tones, checks.packet),
    workflow?.dueOverdue,
  );

  const teamSize = team?.roster?.length || 1;

  const steps = [
    {
      id: "faculty",
      participants: [{ label: "Solo", count: 1 }],
      title: "Prepare for Course Observations",
      ...dossierStepCaption(team),
      tone: tones.faculty,
      dues: dues.faculty,
      ...renderDueEditor?.("faculty"),
    },
    {
      id: "observation",
      participants: [{ label: "Solo", count: 1 }],
      title: "Create Course Observation(s)",
      caption: observationCaptionText,
      captionTone: observationCaptionText !== "None yet" ? "positive" : "muted",
      tone: tones.observation,
      checks: checks.observation,
      checkHeading: "Submitted Observation",
      dues: dues.observation,
    },
    {
      id: "prepare-comprehensive",
      participants: [{ label: "Solo", count: 1 }],
      title: "Prepare for Comprehensive Review",
      tone: tones["prepare-comprehensive"],
      dues: dues["prepare-comprehensive"],
    },
    {
      id: "comprehensive",
      participants: [{ label: "All team members", count: teamSize }],
      title: "Create Comprehensive Review Collaboratively",
      caption: formStatusLabel(comprehensive),
      captionTone: comprehensive?.status === "submitted" ? "positive" : "muted",
      tone: tones.comprehensive,
      checks: checks.comprehensive,
      checkHeading: "Acknowledged",
      dues: dues.comprehensive,
    },
    {
      id: "letter",
      participants: [
        { label: "Lead writes", count: 1 },
        { label: "Members review", count: Math.max(0, teamSize - 1) },
      ],
      title: isLead
        ? "Write Letter of Recommendation"
        : "Review and Acknowledge Letter of Recommendation",
      tone: tones.letter,
      checks: checks.letter,
      checkHeading: "Acknowledged",
      dues: dues.letter,
      ...renderDueEditor?.("letter"),
    },
    {
      id: "packet",
      participants: [{ label: "Lead submits", count: 1 }],
      title: "Review Responses and Finalize Packet",
      tone: tones.packet,
      checks: checks.packet,
      checkHeading: "Responded",
      dues: dues.packet,
      ...renderDueEditor?.("packet"),
    },
  ];

  return (
    <WorkflowPath
      hasLargeArrows
      className="mt-2"
      steps={steps.map((step) => markOpening(step, openingId))}
      activeId={activeId}
      onSelect={onSelect}
      currentStepId={currentStepId}
    />
  );
}

export default FetWorkflow;
