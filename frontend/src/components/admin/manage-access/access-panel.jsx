import { useState } from 'react'
import CardOrTableView from '../../table/card-or-table-view.jsx'
import useAccess from '../../../hooks/admin/use-access.js'
import useToast from '../../../hooks/use-toast.js'
import { cycleSort, matchesAnyText } from '../../../lib/table/list-helpers.js'
import { SMALL_PRIMARY_BUTTON, SMALL_SECONDARY_BUTTON } from '../../button-styles.js'
import RevertBannerDialog from '../revert-banner-dialog.jsx'
import { ACCESS_COLUMNS, ACCESS_FILTERS, BANNER_DIFFERS, differsFromBanner, sortAccessRows } from './access-columns.jsx'
import { isOfficeRole } from '../../../lib/admin/manage-access/access-roles.js'
import GrantAccessDialog from './grant-access-dialog.jsx'
import RevokeAccessDialog from './revoke-access-dialog.jsx'

const TABLE_ID = 'admin-manage-access'
const NO_FILTERS = { scope: '', role: '', banner: '' }

function matchesFilters(row, search, filters) {
  if (filters.role && row.role !== filters.role) {
    return false
  }

  if (filters.banner === BANNER_DIFFERS && !differsFromBanner(row)) {
    return false
  }

  return matchesAnyText([row.name, row.email, row.department, row.roleLabel, row.place], search)
}

function grantAgainBody(row) {
  if (isOfficeRole(row.role)) {
    return { role: row.role, kind: 'faculty', id: row.facultyId, place: row.place }
  }

  return { role: row.role, kind: 'staff', id: row.staffId }
}

function BannerDiffersNotice({ count, isShowingOnly, onShowOnly }) {
  if (count === 0) {
    return null
  }

  const noun = count === 1 ? 'chair or dean differs' : 'chairs and deans differ'

  return (
    <div role="status" className="mb-3 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-orange-200 bg-orange-50 px-4 py-3">
      <div className="text-sm text-orange-800">
        <p className="font-semibold">{count} {noun} from Banner</p>
        <p>Banner pulls leave these alone. Use Match Banner on a row to take Banner&apos;s value instead.</p>
      </div>
      {isShowingOnly ? null : (
        <button type="button" onClick={onShowOnly} className={SMALL_SECONDARY_BUTTON}>
          Show only these
        </button>
      )}
    </div>
  )
}

function matchBannerAdapter(row, matchBanner) {
  return {
    isPending: matchBanner.isPending,
    isError: matchBanner.isError,
    error: matchBanner.error,
    mutate(_fieldKey, options) {
      matchBanner.mutate({ role: row.role, facultyId: row.facultyId }, options)
    },
  }
}

function AccessPanel() {
  const [filters, setFilters] = useState(NO_FILTERS)
  const [search, setSearch] = useState('')
  const [sort, setSort] = useState(null)
  const [isGranting, setIsGranting] = useState(false)
  const [revoking, setRevoking] = useState(null)
  const [matching, setMatching] = useState(null)
  const [grantingAgain, setGrantingAgain] = useState(null)
  const showToast = useToast()
  const { access, grant, revoke, matchBanner } = useAccess(filters.scope || 'current')
  const allRows = access.data?.access ?? []
  const rows = sortAccessRows(allRows.filter((row) => matchesFilters(row, search, filters)), sort)
  const differsCount = allRows.filter(differsFromBanner).length

  function setFilter(key, value) {
    setFilters((current) => ({ ...current, [key]: value }))
  }

  async function grantPerson({ body, name }) {
    await grant.mutateAsync(body)
    showToast(`${name} now has that access`)
  }

  async function grantAgain(row) {
    if (grant.isPending) {
      return
    }

    setGrantingAgain(row)

    try {
      await grant.mutateAsync(grantAgainBody(row))
      showToast(`Granted ${row.roleLabel} to ${row.name} again`)
    } catch (error) {
      showToast(error?.message || 'Could not grant access', 'error')
    } finally {
      setGrantingAgain(null)
    }
  }

  async function revokeRow(row) {
    const id = row.source === 'office' ? row.grantId : row.staffId

    await revoke.mutateAsync({ role: row.role, id })
    showToast(`Revoked ${row.roleLabel} from ${row.name}`)
  }

  function openMatch(row) {
    matchBanner.reset()
    setMatching(row)
  }

  function actionsFor(row) {
    const actions = []

    if (differsFromBanner(row)) {
      actions.push({ label: 'Match Banner', onClick: openMatch })
    }

    if (!row.isActive) {
      actions.push({
        label: grantingAgain === row ? 'Granting...' : 'Grant again',
        onClick: grantAgain,
        isDisabled: grant.isPending,
      })
    } else if (row.isSelf && row.role === 'admin') {
      actions.push({ label: 'You cannot revoke your own admin access', isDisabled: true })
    } else {
      actions.push({ label: row.source === 'office' ? 'End term' : `Revoke ${row.roleLabel}`, onClick: setRevoking })
    }

    return actions
  }

  const grantButton = (
    <button type="button" onClick={() => setIsGranting(true)} className={SMALL_PRIMARY_BUTTON}>
      Grant Access
    </button>
  )

  return (
    <>
      <BannerDiffersNotice
        count={differsCount}
        isShowingOnly={filters.banner === BANNER_DIFFERS}
        onShowOnly={() => setFilter('banner', BANNER_DIFFERS)}
      />

      <CardOrTableView
        tableId={TABLE_ID}
        hasLoaded={access.isSuccess && !access.isPlaceholderData}
        title="Manage Access"
        columns={ACCESS_COLUMNS}
        rows={rows}
        sort={sort}
        onSort={(key) => setSort(cycleSort(sort?.key, sort?.dir, key))}
        filters={ACCESS_FILTERS}
        search={search}
        onSearchChange={setSearch}
        selectValues={filters}
        onSelectChange={setFilter}
        allCount={allRows.length}
        getRowChoices={actionsFor}
        titleExtra={grantButton}
        isLoading={access.isLoading}
        isFetching={access.isFetching}
        hasError={access.isError}
        emptyLabel={filters.scope === 'revoked' ? 'No one has had access revoked.' : 'No one to show.'}
      />

      {isGranting ? <GrantAccessDialog onGrant={grantPerson} onClose={() => setIsGranting(false)} /> : null}

      {revoking ? (
        <RevokeAccessDialog row={revoking} onRevoke={revokeRow} onClose={() => setRevoking(null)} />
      ) : null}

      {matching ? (
        <RevertBannerDialog
          target={{ fieldKey: matching.role, label: matching.roleLabel }}
          currentValue={matching.banner.ourValue}
          bannerValue={matching.banner.value}
          revert={matchBannerAdapter(matching, matchBanner)}
          title={`Match ${matching.roleLabel.toLowerCase()} to Banner?`}
          confirmLabel="Match Banner"
          pendingLabel="Matching..."
          onClose={() => setMatching(null)}
        />
      ) : null}
    </>
  )
}

export default AccessPanel
