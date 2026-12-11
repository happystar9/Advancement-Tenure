import { useState } from 'react'
import useDossierFacultyTables from '../../../hooks/admin/use-dossier-faculty-tables.js'
import { TABLES } from '../../../lib/table/role-tables.js'
import { cycleSort } from '../../../lib/table/list-helpers.js'
import DataTable from '../../table/data-table.jsx'

const EMPTY_FILTERS = { search: '', department: '', division: '' }

const FACULTY_FILTERS = [
  { type: 'search', placeholder: 'Search all faculty...' },
  { type: 'select', key: 'department', label: 'Department' },
  { type: 'select', key: 'division', label: 'Division' },
]

function nextSort(sort, key) {
  return cycleSort(sort?.key, sort?.dir, key)
}

function hasActiveFilters(filters) {
  return Object.keys(EMPTY_FILTERS).some((key) => filters[key] !== EMPTY_FILTERS[key])
}

// Every faculty member in two tables: dossiers waiting for approval on top, everyone else below.
function AdminDossiersPanel({ onOpenDossier, onOpenRecord }) {
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [isFiltersOpen, setIsFiltersOpen] = useState(false)
  const [needsSort, setNeedsSort] = useState(null)
  const [otherSort, setOtherSort] = useState(null)
  const { needs, other, selectOptions } = useDossierFacultyTables(filters, needsSort, otherSort)

  return (
    <div className="grid gap-4">
      <DataTable
        title={TABLES['admin-dossiers'].title}
        columns={TABLES['admin-dossiers'].columns}
        rows={needs.rows}
        rowMode="navigate"
        onRowNavigate={onOpenDossier}
        onNameClick={onOpenDossier}
        getRowHint={(row) => `Review dossier for ${row.name}`}
        filters={FACULTY_FILTERS}
        search={filters.search}
        onSearchChange={(search) => setFilters((previous) => ({ ...previous, search }))}
        selectValues={filters}
        selectOptions={selectOptions}
        onSelectChange={(key, value) => setFilters((previous) => ({ ...previous, [key]: value }))}
        filterToggle={{ isOpen: isFiltersOpen, onToggle: () => setIsFiltersOpen((isOpen) => !isOpen) }}
        hasActiveFilters={hasActiveFilters(filters)}
        onClearFilters={() => setFilters(EMPTY_FILTERS)}
        sort={needsSort}
        onSort={(key) => setNeedsSort(nextSort(needsSort, key))}
        allCount={needs.allCount}
        emptyLabel={TABLES['admin-dossiers'].emptyLabel}
        isLoading={needs.isLoading}
        isFetching={needs.isFetching}
        hasError={needs.hasError}
      />

      <DataTable
        title={<span className="text-lg">All other faculty</span>}
        columns={TABLES['admin-faculty'].columns}
        rows={other.rows}
        rowMode="navigate"
        onRowNavigate={onOpenRecord}
        onNameClick={onOpenRecord}
        getRowHint={(row) => `Open faculty record for ${row.name}`}
        search={filters.search}
        sort={otherSort}
        onSort={(key) => setOtherSort(nextSort(otherSort, key))}
        allCount={other.allCount}
        emptyLabel="No other faculty found."
        isLoading={other.isLoading}
        isFetching={other.isFetching}
        hasError={other.hasError}
      />
    </div>
  )
}

export default AdminDossiersPanel
