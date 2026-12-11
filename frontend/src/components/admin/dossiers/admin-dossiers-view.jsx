import { useState } from 'react'
import { useAaNeedsCount } from '../../../hooks/admin/use-aa-upload.js'
import useDetailTabs from '../../../hooks/table/use-detail-tabs.js'
import {
  ALL_FACULTY_LAYOUT,
  NEEDS_LAYOUT,
  shouldSwitchToAllFaculty,
  startingDossierLayout,
} from '../../../lib/admin/dossiers/dossier-layout.js'
import AaLayoutToggle from '../aa-upload/aa-layout-toggle.jsx'
import RoleTablesPanel from '../../role/role-tables-panel.jsx'
import RowDetail from '../../row-detail/row-detail.jsx'
import SectionTabs from '../../section-tabs.jsx'
import AdminDossiersPanel from './admin-dossiers-panel.jsx'

const NEEDS_TABLE = { tableId: 'admin-dossiers' }
const PAGE_TABS = [{ id: 'dossiers', label: 'Dossiers' }]

function AllFacultyDossiers({ toggle }) {
  const details = useDetailTabs()
  const activeTab = details.detailTabs.find((tab) => tab.id === details.activeDetailId)

  function openWith(detailView) {
    return (row) => details.openDetailTab({ ...row, detailView })
  }

  return (
    <>
      <SectionTabs
        tabs={PAGE_TABS}
        activeId="dossiers"
        onChange={() => details.changeDetail(null)}
        trailing={toggle}
        detailTabs={details.detailTabs}
        activeDetailId={details.activeDetailId}
        onDetailChange={details.changeDetail}
        onDetailClose={details.closeDetailTab}
      />
      {activeTab ? (
        <RowDetail
          key={activeTab.id}
          row={activeTab}
          onClose={() => details.closeDetailTab(activeTab.id)}
          hasFacultyRecord
          initialFacultyView={activeTab.detailView}
        />
      ) : null}
      <div className={activeTab ? 'hidden' : undefined}>
        <AdminDossiersPanel onOpenDossier={openWith('dossier')} onOpenRecord={openWith('record')} />
      </div>
    </>
  )
}

// The admin Dossiers page: the dossiers needing approval, or every faculty member in two tables.
function AdminDossiersView({ initialFilters }) {
  const needs = useAaNeedsCount(NEEDS_TABLE)
  const [layout, setLayout] = useState(null)
  const [hadNeeds, setHadNeeds] = useState(false)
  const [isDetailOpen, setIsDetailOpen] = useState(false)

  if (!layout && needs.hasLoaded) {
    setLayout(startingDossierLayout(needs.count))
  }

  if (needs.count > 0 && !hadNeeds) {
    setHadNeeds(true)
  }

  if (shouldSwitchToAllFaculty({ layout, hadNeeds, needsCount: needs.count, isFetching: needs.isFetching, isDetailOpen })) {
    setLayout(ALL_FACULTY_LAYOUT)
    setHadNeeds(false)
  }

  function chooseLayout(isNextAllFaculty) {
    setLayout(isNextAllFaculty ? ALL_FACULTY_LAYOUT : NEEDS_LAYOUT)
    setHadNeeds(false)
    setIsDetailOpen(false)
  }

  if (!layout) {
    return <p className="text-sm text-gray-500">Loading...</p>
  }

  const isAllFaculty = layout === ALL_FACULTY_LAYOUT
  const toggle = (
    <AaLayoutToggle needsText="Needs approval" isAllFaculty={isAllFaculty} onChange={chooseLayout} />
  )

  if (isAllFaculty) {
    return (
      <div className="grid gap-4">
        <AllFacultyDossiers toggle={toggle} />
      </div>
    )
  }

  return (
    <RoleTablesPanel
      roleName="admin"
      tableId={NEEDS_TABLE.tableId}
      pageTabs={{ tabs: PAGE_TABS, activeId: 'dossiers', onChange: () => {}, trailing: toggle }}
      hasFilterToggle
      initialFilters={initialFilters}
      onDetailStateChange={setIsDetailOpen}
      getRowHint={(row) => `Open ${row.name}`}
    />
  )
}

export default AdminDossiersView
