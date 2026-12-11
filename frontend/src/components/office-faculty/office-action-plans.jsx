import { useState } from 'react'
import { AA_UPLOAD_SECTIONS } from '../../lib/admin/aa-upload/aa-upload-sections.js'
import { ACTION_PLAN_BUTTON } from '../../lib/office-faculty/action-plan-folders.js'
import { TABLES } from '../../lib/table/role-tables.js'
import AaLayoutToggle from '../admin/aa-upload/aa-layout-toggle.jsx'
import AaUploadPanel from '../admin/aa-upload/aa-upload-panel.jsx'
import RoleTablesPanel from '../role/role-tables-panel.jsx'
import SectionTabs from '../section-tabs.jsx'
import ActionPlanUploadDialog from './action-plan-upload-dialog.jsx'

const SECTION = { ...AA_UPLOAD_SECTIONS.actionPlan, tableId: 'office-action-plans' }
const PAGE_TABS = [{ id: SECTION.view, label: 'Upload action plans', title: SECTION.description }]

function facultySource(viewer, facultyTableId) {
  return {
    roleName: viewer.roleName,
    facultyTable: { ...TABLES[facultyTableId], excludesSelf: true },
    facultyTableId: `${facultyTableId}-action-plans`,
  }
}

// The admin Action Plans page for a chair's department or a dean's division.
function OfficeActionPlans({ viewer, facultyTableId }) {
  const [isAllFaculty, setIsAllFaculty] = useState(false)
  const [cardView, setCardView] = useState('cards')
  const [target, setTarget] = useState(null)

  function openUpload(row) {
    setTarget({ facultyId: String(row.facultyId ?? row.id), facultyName: row.name })
  }

  function rowActions(row) {
    return [{ label: ACTION_PLAN_BUTTON, onClick: () => openUpload(row) }]
  }

  const toggle = <AaLayoutToggle section={SECTION} isAllFaculty={isAllFaculty} onChange={setIsAllFaculty} />
  const pageTabs = { tabs: PAGE_TABS, activeId: SECTION.view, onChange: () => {}, trailing: toggle }

  return (
    <div className="grid gap-4">
      {isAllFaculty ? (
        <>
          <SectionTabs {...pageTabs} />
          <AaUploadPanel
            section={SECTION}
            source={facultySource(viewer, facultyTableId)}
            onUpload={openUpload}
            onNameClick={openUpload}
            getActions={rowActions}
          />
        </>
      ) : (
        <RoleTablesPanel
          roleName={viewer.roleName}
          facultyId={viewer.facultyId}
          tableId={SECTION.tableId}
          pageTabs={pageTabs}
          hasFilterToggle
          cardView={cardView}
          onCardViewChange={setCardView}
          onRowNavigate={openUpload}
          onNameClick={openUpload}
          getRowHint={(row) => `${ACTION_PLAN_BUTTON} for ${row.name}`}
          getExpandActions={rowActions}
        />
      )}

      {target ? (
        <ActionPlanUploadDialog
          viewer={viewer}
          facultyId={target.facultyId}
          facultyName={target.facultyName}
          onClose={() => setTarget(null)}
        />
      ) : null}
    </div>
  )
}

export default OfficeActionPlans
