import useOpenReviewFolder from '../../hooks/docs/use-open-review-folder.js'
import useViewer from '../../hooks/login/use-viewer.js'

function DownloadIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"
      strokeLinejoin="round" className="h-4 w-4 shrink-0" aria-hidden="true">
      <path d="M12 4v11m0 0-4-4m4 4 4-4M5 19h14" />
    </svg>
  )
}

function PacketSharePointButton({ row }) {
  const viewer = useViewer()
  const { openFolder, canOpen } = useOpenReviewFolder(row.id, viewer, 'review')

  if (viewer.roleName !== 'admin' || !row.isFetForward || !canOpen) {
    return null
  }

  function open(event) {
    event.stopPropagation()
    openFolder()
  }

  return (
    <button
      type="button"
      onClick={open}
      title="Opens the full packet in SharePoint, where you can download it"
      className="inline-flex cursor-pointer items-center gap-2 whitespace-nowrap rounded-lg border border-badger-300 bg-white px-3.5 py-1.5 text-[13px] font-semibold text-badger-800 shadow-sm hover:bg-badger-50"
    >
      <DownloadIcon />
      Download packet
    </button>
  )
}

export default PacketSharePointButton
