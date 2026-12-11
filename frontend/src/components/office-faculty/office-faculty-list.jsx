import { useState } from 'react'
import RoleTablesPanel from '../role/role-tables-panel.jsx'
import { useHasFetReview } from '../../hooks/office-faculty/use-faculty-fet-team.js'
import useRowChooser from '../../hooks/table/use-row-chooser.js'
import FetTeamChooser from '../fet-groups/fet-team-chooser.jsx'
import { ACTION_PLAN_BUTTON } from '../../lib/office-faculty/action-plan-folders.js'
import ActionPlanUploadDialog from './action-plan-upload-dialog.jsx'

function OfficeFacultyList({ viewer, tableId, onOpenProgress }) {
  const [uploadRow, setUploadRow] = useState(null)
  const hasFetReview = useHasFetReview(viewer)
  const { chooser, closeChooser, openRow } = useRowChooser(function rowChoices(row) {
    const actionPlan = { label: ACTION_PLAN_BUTTON, onClick: setUploadRow }

    if (!hasFetReview(row.id)) {
      return [{ label: 'No review in progress', isDisabled: true }, actionPlan]
    }

    return [{ label: 'See full review progress', onClick: onOpenProgress }, actionPlan]
  }, undefined, { shouldAlwaysShowMenu: true })

  // The name goes straight to review progress; faculty with no review get the row menu instead.
  function openFromName(row, event) {
    if (hasFetReview(row.id)) {
      onOpenProgress(row)
      return
    }

    openRow(row, event)
  }

  return (
    <>
      <RoleTablesPanel
        roleName={viewer.roleName}
        facultyId={viewer.facultyId}
        tableId={tableId}
        hasFilterToggle
        onRowNavigate={openRow}
        onNameClick={openFromName}
        getRowHint={(row) => `Click for options for ${row.name}`}
      />
      {chooser ? <FetTeamChooser chooser={chooser} onClose={closeChooser} /> : null}
      {uploadRow ? (
        <ActionPlanUploadDialog
          viewer={viewer}
          facultyId={String(uploadRow.id)}
          facultyName={uploadRow.name}
          onClose={() => setUploadRow(null)}
        />
      ) : null}
    </>
  )
}

export default OfficeFacultyList
