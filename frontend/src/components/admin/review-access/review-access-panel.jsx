import { useState } from 'react'
import useReviewAccess from '../../../hooks/admin/use-review-access.js'
import useReviewAccessFilters from '../../../hooks/admin/use-review-access-filters.js'
import useReviewSelection from '../../../hooks/admin/use-review-selection.js'
import CardOrTableView from '../../table/card-or-table-view.jsx'
import AccessBulkRevoke from './access-bulk-revoke.jsx'
import { ACCESS_FILTERS, accessColumns, reviewTypeOptions } from './access-columns.jsx'
import ManageAccessDialog from './manage-access-dialog.jsx'
import { CLEAR_LINK } from '../../button-styles.js'

const TABLE_ID = 'admin-review-access'

function toRow(review) {
  return { ...review, id: review.reviewId, name: review.candidateName }
}

function hasActiveFilters(filters) {
  return Boolean(filters.search || filters.status || filters.type)
}

function AccessIntro({ access }) {
  return (
    <>
      <p className="text-sm text-gray-600">
        Faculty evaluation teams can open the candidate&apos;s dossier until the date shown. SharePoint uses the same window.
      </p>
      {access.isError && (
        <p role="alert" className="rounded-lg bg-red-50 p-4 text-sm text-red-700">{access.error.message}</p>
      )}
      {access.data && access.data.configured === false && (
        <p role="alert" className="rounded-lg bg-orange-50 p-4 text-sm text-orange-900">
          SharePoint sharing is not configured. The app still enforces these end dates.
        </p>
      )}
    </>
  )
}

function ReviewAccessPanel({ initialStatus = '' }) {
  const { access, grant, revoke, retry, revokeMany } = useReviewAccess()
  const reviews = access.data?.reviews ?? []
  const { filters, setFilter, resetFilters, visible } = useReviewAccessFilters(reviews, initialStatus)
  const selection = useReviewSelection(visible.map((review) => review.reviewId))
  const [isFiltersOpen, setIsFiltersOpen] = useState(Boolean(initialStatus))
  const [openReviewId, setOpenReviewId] = useState(null)
  const openReview = reviews.find((review) => review.reviewId === openReviewId) ?? null

  function openRow(row) {
    setOpenReviewId(row.reviewId)
  }

  const toolbarExtra = (
    <>
      {hasActiveFilters(filters) ? (
        <button type="button" onClick={resetFilters} className={CLEAR_LINK}>Clear filters</button>
      ) : null}
      <AccessBulkRevoke selection={selection} revokeMany={revokeMany} />
    </>
  )

  return (
    <section className="grid gap-4">
      <AccessIntro access={access} />

      <CardOrTableView
        tableId={TABLE_ID}
        title="SharePoint Access"
        hasLoaded={access.isSuccess}
        columns={accessColumns(selection, visible.length)}
        rows={visible.map(toRow)}
        filters={ACCESS_FILTERS}
        search={filters.search}
        onSearchChange={(value) => setFilter('search', value)}
        selectValues={{ status: filters.status, type: filters.type }}
        selectOptions={{ type: reviewTypeOptions(reviews) }}
        onSelectChange={setFilter}
        filterToggle={{ isOpen: isFiltersOpen, onToggle: () => setIsFiltersOpen((isOpen) => !isOpen) }}
        allCount={reviews.length}
        onRowNavigate={openRow}
        getActions={() => [{ label: 'Manage access', onClick: openRow }]}
        titleExtra={toolbarExtra}
        emptyLabel="No evaluation teams yet."
        isLoading={access.isPending}
        hasError={access.isError}
      />

      {openReview ? (
        <ManageAccessDialog
          key={openReview.reviewId}
          review={openReview}
          grant={grant}
          revoke={revoke}
          retry={retry}
          onClose={() => setOpenReviewId(null)}
        />
      ) : null}
    </section>
  )
}

export default ReviewAccessPanel
