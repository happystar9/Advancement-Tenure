import useBannerSync from '../../hooks/admin/use-banner-sync.js'
import Spinner from '../spinner.jsx'

function coursesText(result) {
  if (result.isCoursesKept) {
    return 'Banner returned no course sections, so the saved courses were kept.'
  }

  const count = result.coursesSaved ?? 0

  return `${count} course ${count === 1 ? 'section' : 'sections'} saved.`
}

function successText(result) {
  const count = result.newConflicts

  if (count === 0) {
    return `Pulled from Banner. Nothing new to review. ${coursesText(result)}`
  }

  return `Pulled from Banner. ${count} new ${count === 1 ? 'conflict' : 'conflicts'} to review. ${coursesText(result)}`
}

function SyncSuccess({ result }) {
  return (
    <p role="status" className="rounded-lg bg-green-50 px-3 py-2 text-sm font-medium text-green-800 ring-1 ring-green-200">
      {successText(result)}
    </p>
  )
}

function BannerSyncPanel() {
  const sync = useBannerSync()

  return (
    <div className="grid justify-items-end gap-2">
      <button
        type="button"
        onClick={() => sync.mutate()}
        disabled={sync.isPending}
        className="inline-flex cursor-pointer items-center gap-2 rounded-lg bg-badger-800 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
      >
        <Spinner isActive={sync.isPending} />
        {sync.isPending ? 'Pulling from Banner...' : 'Pull faculty from Banner'}
      </button>
      {sync.isError && (
        <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{sync.error.message}</p>
      )}
      {sync.isSuccess && <SyncSuccess result={sync.data} />}
    </div>
  )
}

export default BannerSyncPanel
