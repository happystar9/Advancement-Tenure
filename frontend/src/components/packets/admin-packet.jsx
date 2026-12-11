import useOpenReviewSection from '../../hooks/docs/use-open-review-section.js'
import {
  comprehensiveDocId,
  comprehensiveViewPath,
  letterViewPath,
  missingPacketPieces,
} from '../../lib/table/packet-pieces.js'
import AdminAtActions from '../atc/admin-at-actions.jsx'
import PacketObservationsMenu from './packet-observations-menu.jsx'
import PacketResponsesRow from './packet-responses-row.jsx'
import PacketRow from './packet-row.jsx'
import openInNewTab from '../../lib/open-in-new-tab.js'

function fileOrPage(docId, path, onViewFile) {
  if (docId) {
    return () => onViewFile(docId)
  }

  return () => openInNewTab(path)
}

function MissingPieces({ pieces }) {
  if (pieces.length === 0) {
    return null
  }

  return (
    <li className="flex flex-wrap items-start justify-between gap-3 px-4 py-3">
      <span className="text-sm font-medium text-badger-800">Missing pieces</span>
      <ul className="grid gap-1 text-right text-xs font-medium text-red-700">
        {pieces.map((piece) => <li key={piece}>{piece}</li>)}
      </ul>
    </li>
  )
}

function AdminPacket({ row, reviewId, viewer, packet, onViewFile, headerAction = null }) {
  const { observations, observationChecks, comprehensive, letterDocId, responses, responsePeople } = packet
  const { openSection } = useOpenReviewSection(reviewId, viewer)
  const hasLetterFile = Boolean(letterDocId)
  const isSubmitted = Boolean(row.isFetForward)
  const observationCount = observations.length
  const pieces = missingPacketPieces({ row, observationChecks, comprehensive, hasLetterFile, responses })

  return (
    <section className="rounded-2xl border border-badger-100 bg-white px-5 py-5 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <h2 className="text-lg font-semibold text-badger-800">Final FET packet</h2>
        {headerAction}
      </div>
      <p className={`mt-2 text-sm ${isSubmitted ? 'text-badger-800' : 'font-medium text-red-700'}`}>
        {isSubmitted
          ? 'The FET has submitted this packet to administration.'
          : 'The FET has not submitted this packet to administration.'}
      </p>
      <ul className="mt-4 divide-y divide-badger-100 border-t border-badger-100">
        <PacketRow label="Course observations" value={observationCount ? String(observationCount) : 'None'}>
          <PacketObservationsMenu reviewId={reviewId} observations={observations} onViewFile={onViewFile} />
        </PacketRow>
        <PacketRow label="Comprehensive review" value={comprehensive.record?.status || 'Not started'}
          actionLabel="View comprehensive review"
          onAction={fileOrPage(comprehensiveDocId(comprehensive), comprehensiveViewPath(reviewId, row), onViewFile)} />
        <PacketRow label="Letter of Recommendation" value={row.letter || 'Awaiting'}
          actionLabel="View FET Letter" onAction={fileOrPage(letterDocId, letterViewPath(reviewId, row), onViewFile)} />
        <PacketResponsesRow row={row} reviewId={reviewId} viewer={viewer} responses={responses} people={responsePeople}
          onOpenFolder={() => openSection('letters')} onViewFile={onViewFile} />
        <MissingPieces pieces={pieces} />
      </ul>
      {isSubmitted ? <AdminAtActions row={row} reviewId={reviewId} viewer={viewer} hasSend={false} /> : null}
    </section>
  )
}

export default AdminPacket
