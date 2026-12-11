import { useState } from 'react'
import useAaUploadTables from '../../../hooks/admin/use-aa-upload-tables.js'
import { DEPARTMENT, DIVISION, DOSSIER_DUE, NAME, RANK, REVIEW_TYPE } from '../../../lib/table/role-table-columns.js'
import DataTable from '../../table/data-table.jsx'
import Pill from '../../pill.jsx'
import { cycleSort } from '../../../lib/table/list-helpers.js'
import OnFilePill from '../../table/on-file-pill.jsx'
import MouUploadedCell from '../mou-uploaded-cell.jsx'

// The upload column is narrow, so its label wraps inside the button instead of spilling into the next column.
const TABLE_UPLOAD_BUTTON =
  'max-w-full cursor-pointer rounded-lg bg-badger-700 px-2.5 py-1 text-center text-[11px] font-semibold leading-tight text-white hover:bg-badger-800'

const EMPTY_FILTERS = { search: '', department: '', division: '' }

const AA_FILTERS = [
  { type: 'search', placeholder: 'Search all faculty...' },
  { type: 'select', key: 'department', label: 'Department' },
  { type: 'select', key: 'division', label: 'Division' },
]

function SectionStatus({ section, row }) {
  if (section.isOptional) {
    return <OnFilePill isOnFile={Boolean(row[section.hasKey])} />
  }

  return row[section.hasKey] ? (
    <Pill tone="green">On file</Pill>
  ) : (
    <Pill tone="orangeStrong">Needed</Pill>
  )
}

function statusColumn(section) {
  return {
    key: section.hasKey,
    label: section.statusLabel,
    render: (row) => <SectionStatus section={section} row={row} />,
  }
}

// Once a person has files, the button opens the same dialog to manage them.
function uploadLabel(section, row) {
  return section.manageLabel && row[section.fileCountKey] > 0 ? section.manageLabel : section.uploadLabel
}

function rowActions(section, row, onUpload, getActions) {
  return getActions ? getActions(row) : [{ label: uploadLabel(section, row), onClick: onUpload }]
}

function uploadColumn(section, onUpload, getActions) {
  return {
    key: 'upload',
    label: '',
    isSortable: false,
    render: (row) => (
      <div className="flex flex-col items-end gap-1.5">
        {rowActions(section, row, onUpload, getActions).map((action) => (
          <button
            key={action.label}
            type="button"
            onClick={(event) => {
              event.stopPropagation()
              action.onClick(row)
            }}
            className={TABLE_UPLOAD_BUTTON}
          >
            {action.label}
          </button>
        ))}
      </div>
    ),
  }
}

function uploadedColumn(isInReview) {
  return {
    key: 'mouUploadedAt',
    label: 'Date Uploaded',
    render: (row) => <MouUploadedCell row={row} isInReview={isInReview} />,
  }
}

// MOUs/LOAs show the newest upload date and file count in place of the yes/no status.
function fileColumns(section, isInReview) {
  if (section.hasUploadedColumn) {
    return [uploadedColumn(isInReview)]
  }

  return isInReview ? [statusColumn(section)] : []
}

function nextSort(sort, key) {
  return cycleSort(sort?.key, sort?.dir, key)
}

function hasActiveFilters(filters) {
  return Object.keys(EMPTY_FILTERS).some((key) => filters[key] !== EMPTY_FILTERS[key])
}

// source and getActions let a chair or dean reuse this for their own faculty with their own buttons.
function AaUploadPanel({ section, onUpload, onNameClick, source, getActions }) {
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [isFiltersOpen, setIsFiltersOpen] = useState(false)
  const [currentSort, setCurrentSort] = useState(null)
  const [otherSort, setOtherSort] = useState(null)
  const { current, other, selectOptions } = useAaUploadTables(section, filters, currentSort, otherSort, source)

  function rowHint(row) {
    return `${uploadLabel(section, row)} for ${row.name}`
  }

  const upload = uploadColumn(section, onUpload, getActions)

  return (
    <div className="grid gap-4">
      <DataTable
        title="Faculty in a current review"
        columns={[NAME, REVIEW_TYPE, DOSSIER_DUE, DEPARTMENT, DIVISION, ...fileColumns(section, true), upload]}
        rows={current.rows}
        rowMode="navigate"
        onRowNavigate={onUpload}
        onNameClick={onNameClick}
        getRowHint={rowHint}
        filters={AA_FILTERS}
        search={filters.search}
        onSearchChange={(search) => setFilters((previous) => ({ ...previous, search }))}
        selectValues={filters}
        selectOptions={selectOptions}
        onSelectChange={(key, value) => setFilters((previous) => ({ ...previous, [key]: value }))}
        filterToggle={{ isOpen: isFiltersOpen, onToggle: () => setIsFiltersOpen((isOpen) => !isOpen) }}
        hasActiveFilters={hasActiveFilters(filters)}
        onClearFilters={() => setFilters(EMPTY_FILTERS)}
        sort={currentSort}
        onSort={(key) => setCurrentSort(nextSort(currentSort, key))}
        allCount={current.allCount}
        emptyLabel="No faculty are in a current review."
        isLoading={current.isLoading}
        isFetching={current.isFetching}
        hasError={current.hasError}
      />

      <DataTable
        title={<span className="text-lg">All other faculty</span>}
        columns={[NAME, RANK, DEPARTMENT, DIVISION, ...fileColumns(section, false), upload]}
        rows={other.rows}
        rowMode="navigate"
        onRowNavigate={onUpload}
        onNameClick={onNameClick}
        getRowHint={rowHint}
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

export default AaUploadPanel
