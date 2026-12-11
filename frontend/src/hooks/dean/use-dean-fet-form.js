import { useState } from 'react'
import useDeanFet from './use-dean-fet.js'

function useDeanFetForm(viewer) {
  const fet = useDeanFet(viewer)
  const [activeTableId, setActiveTableId] = useState('fet-teams')
  const [createForFacultyId, setCreateForFacultyId] = useState(null)
  const [createForReviewType, setCreateForReviewType] = useState(null)
  const [editingTeam, setEditingTeam] = useState(null)
  const [isCreatingTeam, setIsCreatingTeam] = useState(false)
  const isFetForm = isCreatingTeam || Boolean(editingTeam)

  function changeTable(id) {
    setActiveTableId(id)
  }

  function openCreate() {
    fet.clearSaveError()
    setEditingTeam(null)
    setCreateForFacultyId(null)
    setCreateForReviewType(null)
    setIsCreatingTeam(true)
    setActiveTableId('fet-teams')
  }

  function openCreateFor(person) {
    fet.clearSaveError()
    setEditingTeam(null)
    setCreateForFacultyId(person.id)
    setCreateForReviewType(person.reviewType ?? null)
    setIsCreatingTeam(true)
    setActiveTableId('fet-teams')
  }

  function openEdit(row) {
    const team = fet.teams.find((item) => String(item.id) === String(row.id))

    if (!team) {
      return
    }

    fet.clearSaveError()
    setCreateForFacultyId(null)
    setCreateForReviewType(null)
    setIsCreatingTeam(false)
    setEditingTeam(team)
    setActiveTableId('fet-teams')
  }

  function closeForm() {
    setCreateForFacultyId(null)
    setCreateForReviewType(null)
    setEditingTeam(null)
    setIsCreatingTeam(false)
    fet.clearSaveError()
  }

  async function handleSave(payload) {
    const didSave = await fet.saveTeam(payload)

    if (didSave) {
      closeForm()
    }
  }

  async function handleDelete() {
    if (!editingTeam) {
      return
    }

    const didDelete = await fet.deleteTeam(editingTeam.reviewId)

    if (didDelete) {
      closeForm()
    }
  }

  return {
    fet,
    activeTableId,
    isFetForm,
    createForFacultyId,
    createForReviewType,
    editingTeam,
    changeTable,
    openCreate,
    openCreateFor,
    openEdit,
    closeForm,
    handleSave,
    handleDelete,
  }
}

export default useDeanFetForm
