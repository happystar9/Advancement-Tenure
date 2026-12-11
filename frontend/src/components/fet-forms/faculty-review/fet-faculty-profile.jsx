import FetDetailCard from "../fet-detail-card.jsx";
import { orNotOnFile } from "../../../lib/blank-value.js";

function unitLine(value, unit) {
  const name = String(value ?? "").trim();

  if (name && name !== "—") {
    return `${name} ${unit}`;
  }

  return `${unit.charAt(0).toUpperCase()}${unit.slice(1)} not on file`;
}

function profileRows(team) {
  return [
    { id: "name", label: "Name", value: team?.faculty },
    { id: "department", label: "Department", value: team?.department },
    { id: "division", label: "Division", value: team?.division },
  ];
}

function preventProfileNav(event) {
  event.preventDefault();
}

function FetFacultyProfile({ team, isSummary = false, nameExtra = null }) {
  if (isSummary) {
    return (
      <div className="min-w-0">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <h1 className="text-2xl font-semibold text-badger-800">{orNotOnFile(team?.faculty)}</h1>
          {nameExtra}
        </div>
        <div className="mt-3 grid gap-1 text-sm text-gray-600">
          <p>{unitLine(team?.division, "division")}</p>
          <p>{unitLine(team?.department, "department")}</p>
        </div>
      </div>
    );
  }

  return (
    <FetDetailCard>
      <ul className="divide-y divide-badger-100">
        {profileRows(team).map(function renderRow(row) {
          return (
            <li key={row.id} className="flex items-center justify-between gap-3 px-4 py-3">
              <span className="text-sm font-medium text-badger-800">{row.label}</span>
              <span className="text-right text-sm text-gray-500">{orNotOnFile(row.value)}</span>
            </li>
          );
        })}
        <li className="px-4 py-3">
          <a
            href="/faculty-profile"
            aria-disabled="true"
            tabIndex={-1}
            onClick={preventProfileNav}
            className="inline-block cursor-not-allowed text-sm font-medium text-gray-400 underline"
          >
            View profile
          </a>
        </li>
      </ul>
    </FetDetailCard>
  );
}

export default FetFacultyProfile;
