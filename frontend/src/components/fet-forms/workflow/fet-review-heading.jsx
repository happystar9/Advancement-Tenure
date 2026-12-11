import InfoButton from "../../info-button.jsx";
import { displayReviewType } from "../../../lib/dossier/review-label.js";
import {
  REVIEW_TYPE,
  REVIEW_TYPE_ALIAS,
  reviewTypeKey,
} from "../../../lib/review-types.js";
import { orNotOnFile } from "../../../lib/blank-value.js";

const REVIEW_REASON = {
  [REVIEW_TYPE.tenure]: "Tenure",
  [REVIEW_TYPE.advancement]: "Advancement",
  [REVIEW_TYPE.annual]: "An annual review",
  [REVIEW_TYPE.interim]: "Interim",
  [REVIEW_TYPE_ALIAS.bareTenure]: "Advancement + Tenure",
  [REVIEW_TYPE_ALIAS.bareInterim]: "Advancement + Interim",
  [REVIEW_TYPE.advancementTenure]: "Advancement + Tenure",
  [REVIEW_TYPE.advancementInterim]: "Advancement + Interim",
};

const REVIEW_TYPES_INFO =
  "You are on this faculty member's Faculty Evaluation Team. The type in the heading is the review this packet supports. FET work deals with sensitive information andstays on the team.\n\nAdvancement. A summative recommendation on a move to a higher rank. Teaching, professional development, and service are the criteria.\n\nTenure. A summative recommendation for or against tenure.  Teaching, professional development, and service are the criteria.\n\nInterim. A mandatory tenure-track review about three years after hire. Teaching, professional development, and service are the criteria.\n\nAdvancement + Interim. Rank advancement considered together with the Interim review.";

function reviewReason(reviewType) {
  return REVIEW_REASON[reviewTypeKey(reviewType)] || "A faculty review";
}

function ReviewHeading({ facultyName, reviewType, team }) {
  const typeLabel = displayReviewType(team) || reviewReason(reviewType);

  return (
    <header className="grid gap-3 px-1">
      <p className="text-sm font-semibold uppercase tracking-widest text-orange-600">
        FET overview
      </p>
      <div className="flex items-center gap-2">
        <h1 className="min-w-0 text-3xl font-semibold text-badger-800">
          {facultyName} for {typeLabel}
        </h1>
        <InfoButton
          label="About review types and card colors"
          title="Review types"
          text={REVIEW_TYPES_INFO}
          panelClassName="w-96"
          opensRight
        />
      </div>
      <div className="grid gap-0.5">
        <p className="text-sm text-gray-600">
          <span className="font-medium text-gray-700">Department:</span>{" "}
          {orNotOnFile(team?.department)}
        </p>
        <p className="text-sm text-gray-600">
          <span className="font-medium text-gray-700">Division:</span>{" "}
          {orNotOnFile(team?.division)}
        </p>
      </div>
    </header>
  );
}

export default ReviewHeading;
