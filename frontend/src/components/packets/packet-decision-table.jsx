import { useState } from 'react'
import useReviewSelection from '../../hooks/admin/use-review-selection.js'
import useViewer from '../../hooks/login/use-viewer.js'
import usePacketRecommendations from '../../hooks/packets/use-packet-recommendations.js'
import SelectAllCheckbox from '../table/select-all-checkbox.jsx'
import CardOrTableView from '../table/card-or-table-view.jsx'
import { PACKET_DECISIONS, currentChoiceFor } from '../../lib/packets/packet-decisions.js'
import PacketBulkBar from './packet-bulk-bar.jsx'
import PacketConfirmDialog from './packet-confirm-dialog.jsx'
import { DecisionCell, SelectCell } from './packet-row-cells.jsx'

function decisionColumns({ roleName, columns, selection, selectableCount, canRecord, isBusy, onChoose }) {
  const selectColumn = {
    key: 'select',
    label: <SelectAllCheckbox selection={selection} visibleCount={selectableCount} />,
    isSortable: false,
    headerClass: 'w-12',
    isCardLead: true,
    render: (row) => <SelectCell row={row} selection={selection} isDisabled={!canRecord(row)} />,
  }
  const recommendationColumn = {
    key: 'yourRecommendation',
    label: 'Your recommendation',
    isSortable: false,
    headerClass: 'w-44',
    isCardWide: true,
    render: (row) => (
      <DecisionCell
        row={row}
        choice={currentChoiceFor(roleName, row)}
        isDisabled={!canRecord(row) || isBusy}
        onChoose={onChoose}
      />
    ),
  }

  return [selectColumn, ...columns, recommendationColumn]
}

function PacketDecisionTable({ decisions: roleName, columns, rows, ...tableProps }) {
  const viewer = useViewer()
  const recommendations = usePacketRecommendations(roleName, viewer)
  const canRecord = PACKET_DECISIONS[roleName].canRecord
  const selectableIds = rows.filter(canRecord).map((row) => row.id)
  const selection = useReviewSelection(selectableIds)
  const [choice, setChoice] = useState(null)

  function choose(reviewIds, isRecommended) {
    recommendations.reset()
    setChoice({ reviewIds, isRecommended })
  }

  const tableColumns = decisionColumns({
    roleName,
    columns,
    selection,
    selectableCount: selectableIds.length,
    canRecord,
    isBusy: recommendations.isPending,
    onChoose: choose,
  })

  return (
    <div className="grid gap-3">
      <CardOrTableView
        {...tableProps}
        columns={tableColumns}
        rows={rows}
        titleExtra={(
          <>
            {selectableIds.length > 0 ? (
              <PacketBulkBar
                selection={selection}
                isBusy={recommendations.isPending}
                hasRecommend={false}
                onChoose={choose}
              />
            ) : null}
            {tableProps.titleExtra}
          </>
        )}
      />

      {choice ? (
        <PacketConfirmDialog choice={choice} roleName={roleName} recommendations={recommendations}
          onRecorded={selection.clear} onClose={() => setChoice(null)} />
      ) : null}
    </div>
  )
}

export default PacketDecisionTable
