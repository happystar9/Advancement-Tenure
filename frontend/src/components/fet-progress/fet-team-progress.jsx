import { useState } from 'react'
import FetColorLegend from '../fet-forms/workflow/fet-color-legend.jsx'
import FetTeamGraphic from '../fet-forms/workflow/fet-team-graphic.jsx'
import FetWorkflow from '../fet-forms/workflow/fet-workflow.jsx'
import TeamProgressHeading, { TeamNotFound } from './team-progress-heading.jsx'
import useFetTeamProgress from '../../hooks/fet-forms/page/use-fet-team-progress.js'
import { DossierDueForm, EditDueDateButton, ProgressDueForm } from './progress-due-editor.jsx'
import { hasDueSteps } from '../../lib/fet-progress/progress-due-steps.js'
import { leadName } from '../../lib/table/fet-roster.js'

const DOSSIER_CARD_ID = 'faculty'

function leadNote(team) {
  const lead = leadName(team)

  return lead
    ? `Showing the steps as the FET lead, ${lead}, sees them.`
    : 'This team has no FET lead yet, so step status is not shown.'
}

function ProgressSteps({ team, viewer, canEditDueDates, onSelectStep }) {
  const progress = useFetTeamProgress(team, viewer)
  const [editingCardId, setEditingCardId] = useState('')

  function renderDueForm(cardId) {
    const close = () => setEditingCardId('')

    if (cardId === DOSSIER_CARD_ID) {
      return <DossierDueForm team={team} viewer={viewer} onClose={close} />
    }

    return <ProgressDueForm team={team} viewer={viewer} cardId={cardId} onClose={close} />
  }

  function renderDueEditor(cardId) {
    const isDossierCard = cardId === DOSSIER_CARD_ID

    if (!isDossierCard && !hasDueSteps(cardId)) {
      return null
    }

    const isEditing = editingCardId === cardId

    return {
      cornerAction: (
        <EditDueDateButton isOpen={isEditing} label={isDossierCard ? 'Edit Dossier Due Date' : 'Edit Due Date'}
          onClick={() => setEditingCardId(isEditing ? '' : cardId)} />
      ),
      actions: isEditing ? renderDueForm(cardId) : null,
    }
  }

  if (progress.hasError) {
    return <p role="status" className="px-1 text-sm text-red-700">Could not load this team's FET progress.</p>
  }

  return (
    <div>
      <div className="flex items-center justify-between px-1">
        {progress.isLoading ? <p className="text-xs text-gray-500">Loading progress...</p> : <span />}
        <FetColorLegend />
      </div>
      <FetWorkflow
        onSelect={onSelectStep}
        currentStepId={progress.currentStepId}
        workflow={progress.workflow}
        observations={progress.observations}
        comprehensive={progress.comprehensive}
        responses={progress.responses}
        responsePeople={progress.responsePeople}
        isLead
        team={team}
        renderDueEditor={canEditDueDates ? renderDueEditor : undefined}
      />
    </div>
  )
}

function FetTeamProgress({ team, viewer, isLoading = false, canEditDueDates = false, onSelectStep }) {
  if (!team) {
    return <TeamNotFound isLoading={isLoading} message="This FET team could not be found." />
  }

  return (
    <div className="grid gap-6">
      <TeamProgressHeading team={team} fallbackTitle="FET progress" note={leadNote(team)} />
      <FetTeamGraphic team={team} />
      <ProgressSteps team={team} viewer={viewer} canEditDueDates={canEditDueDates} onSelectStep={onSelectStep} />
    </div>
  )
}

export default FetTeamProgress
