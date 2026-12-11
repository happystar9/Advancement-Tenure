import { useState } from 'react'
import useAaSectionTabs from '../../../hooks/admin/use-aa-section-tabs.js'
import { useAaNeedsCount } from '../../../hooks/admin/use-aa-upload.js'
import useViewer from '../../../hooks/login/use-viewer.js'
import { defaultView } from '../../../hooks/table/use-card-table-view.js'
import useDetailTabs from '../../../hooks/table/use-detail-tabs.js'
import RoleTablesPanel from '../../role/role-tables-panel.jsx'
import AaLayoutToggle, { ALL_FACULTY_LAYOUT } from './aa-layout-toggle.jsx'
import SectionTabs from '../../section-tabs.jsx'
import RowDetail from '../../row-detail/row-detail.jsx'
import AaUploadDialog from './aa-upload-dialog.jsx'
import AaUploadPanel from './aa-upload-panel.jsx'
import { AA_UPLOAD_SECTIONS } from '../../../lib/admin/aa-upload/aa-upload-sections.js'

const SECTIONS = [AA_UPLOAD_SECTIONS.mou, AA_UPLOAD_SECTIONS.annual, AA_UPLOAD_SECTIONS.actionPlan]
const REQUIRED_SECTIONS = [AA_UPLOAD_SECTIONS.mou, AA_UPLOAD_SECTIONS.annual]
const CARD_LAYOUTS = new Set(['cards', 'table'])

function uploadTarget(row) {
  return { facultyId: row.facultyId ?? row.id, facultyName: row.name }
}

// With no faculty needing a file there are no cards, so open on every faculty member instead.
function startingLayout(initialLayout, needs) {
  if (needs.count === 0) {
    return ALL_FACULTY_LAYOUT
  }

  return CARD_LAYOUTS.has(initialLayout) ? initialLayout : defaultView(needs.count)
}

// One Academic Affairs upload page: cards or a table of faculty needing a file, or every faculty member in two tables.
function AaUploadView({ section, initialFilters, initialLayout = '', onSwitchSection }) {
  const viewer = useViewer()
  const [layout, setLayout] = useState(initialLayout === ALL_FACULTY_LAYOUT ? ALL_FACULTY_LAYOUT : null)
  const [target, setTarget] = useState(null)
  const [isCheckingEmpty, setIsCheckingEmpty] = useState(false)
  const needs = useAaNeedsCount(section)
  const sectionTabs = useAaSectionTabs(SECTIONS, REQUIRED_SECTIONS)
  const isAllFaculty = layout === ALL_FACULTY_LAYOUT
  const details = useDetailTabs()

  if (!layout && needs.hasLoaded) {
    setLayout(startingLayout(initialLayout, needs))
  }

  // An upload can empty the cards, so look again once the dialog closes and the count is fresh.
  if (isCheckingEmpty && !needs.isFetching) {
    setIsCheckingEmpty(false)

    if (needs.count === 0) {
      setLayout(ALL_FACULTY_LAYOUT)
    }
  }

  function closeUpload() {
    setTarget(null)

    if (!isAllFaculty) {
      setIsCheckingEmpty(true)
    }
  }

  function openUpload(row) {
    setTarget(uploadTarget(row))
  }

  if (!layout) {
    return <p className="text-sm text-gray-500">Loading...</p>
  }

  function chooseLayout(isNextAllFaculty) {
    setLayout(isNextAllFaculty ? ALL_FACULTY_LAYOUT : defaultView(needs.count))
  }

  function chooseSection(view) {
    const next = SECTIONS.find((item) => item.view === view)

    if (next && next.view !== section.view) {
      onSwitchSection(next, layout)
    }
  }

  // The section tabs and any opened people share one row with the layout toggle at its end.
  const pageTabs = {
    tabs: sectionTabs,
    activeId: section.view,
    onChange: chooseSection,
    trailing: <AaLayoutToggle section={section} isAllFaculty={isAllFaculty} onChange={chooseLayout} />,
  }

  return (
    <div className="grid gap-4">
      {isAllFaculty ? (
        <>
          <SectionTabs
            tabs={pageTabs.tabs}
            activeId={pageTabs.activeId}
            onChange={(view) => (view === section.view ? details.changeDetail(null) : chooseSection(view))}
            trailing={pageTabs.trailing}
            detailTabs={details.detailTabs}
            activeDetailId={details.activeDetailId}
            onDetailChange={details.changeDetail}
            onDetailClose={details.closeDetailTab}
          />
          {details.activeDetailId ? (
            <RowDetail
              key={details.activeDetailId}
              row={details.detailTabs.find((tab) => tab.id === details.activeDetailId)}
              onClose={() => details.closeDetailTab(details.activeDetailId)}
              hasFacultyRecord
              initialFacultyView="record"
            />
          ) : null}
          <div className={details.activeDetailId ? 'hidden' : undefined}>
            <AaUploadPanel section={section} onUpload={openUpload} onNameClick={details.openDetailTab} />
          </div>
        </>
      ) : (
        <RoleTablesPanel
          roleName="admin"
          tableId={section.tableId}
          pageTabs={pageTabs}
          isNameRecordLink
          hasFilterToggle
          initialFilters={initialFilters}
          cardView={layout}
          onCardViewChange={setLayout}
          getRowHint={(row) => `Open ${row.name}`}
          getExpandActions={(row) => [{ label: section.uploadLabel, onClick: () => openUpload(row) }]}
        />
      )}

      {target ? (
        <AaUploadDialog
          section={section}
          viewer={viewer}
          facultyId={target.facultyId}
          facultyName={target.facultyName}
          onClose={closeUpload}
        />
      ) : null}
    </div>
  )
}

export default AaUploadView
