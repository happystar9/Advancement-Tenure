import { useState } from 'react'
import { reviewTypeKey } from '../../lib/review-types.js'
import { toIsoDate } from '../../lib/format-date.js'
import { checkFetComposition } from '../../lib/fet-create/fet-composition.js'
import { candidateAdvancement, defaultTrack, isAdvancementTrack, isFetTrack } from '../../lib/fet-create/fet-review-track.js'
import { EMPTY_SEATS, seatMemberIds, seatsFromRoster } from '../../lib/fet-create/fet-seats.js'
import useSpringDueDate from './use-spring-due-date.js'

function candidateFromTeam(team, pool) {
  const poolRecord = pool.find((member) => String(member.id) === String(team.facultyId))

  return {
    rank: poolRecord?.rank,
    id: team.facultyId,
    name: team.faculty,
    department: team.department,
    division: team.division,
    reviewType: team.reviewFor,
    reviewTypeLabel: team.reviewTypeLabel,
    targetRank: team.targetRank,
  }
}

function findPerson(options, id) {
  return options.find((person) => String(person.id) === String(id)) ?? null
}

function clearCandidateSeat(seats, candidateId) {
  const isCandidate = (id) => String(id) === String(candidateId)

  return {
    ...seats,
    leadId: isCandidate(seats.leadId) ? '' : seats.leadId,
    extraIds: seats.extraIds.map((id) => (isCandidate(id) ? '' : id)),
  }
}

function resolveReviewType({ isReviewTypeEditable, existingTeam, candidate, track }) {
  if (isReviewTypeEditable) {
    return track
  }

  if (existingTeam) {
    return existingTeam.reviewType || existingTeam.reviewFor
  }

  return isFetTrack(candidate?.reviewType) ? candidate.reviewType : track
}

function initialTrack(existingTeam, preselect, preselectedReviewType) {
  if (existingTeam) {
    return defaultTrack(existingTeam.reviewType)
  }

  if (isFetTrack(preselectedReviewType)) {
    return defaultTrack(preselectedReviewType)
  }

  return defaultTrack(preselect?.reviewType, candidateAdvancement(preselect).status !== 'top')
}

function useFetCreateForm({
  facultyOptions,
  pool,
  existingTeam,
  preselectedFacultyId,
  preselectedReviewType,
  isReviewTypeEditable,
}) {
  const isEditing = Boolean(existingTeam)
  const preselect = findPerson(facultyOptions, preselectedFacultyId)
  const [selectedFacultyId, setSelectedFacultyId] = useState(preselect?.id ?? '')
  const [seats, setSeats] = useState(() => (
    existingTeam ? seatsFromRoster(existingTeam.roster, existingTeam) : EMPTY_SEATS
  ))
  // null until someone picks a date, so a new team keeps the spring default once it loads.
  const [chosenDueDate, setDueDate] = useState(() => (existingTeam ? toIsoDate(existingTeam.due) : null))
  const springDueDate = useSpringDueDate()
  const dueDate = chosenDueDate ?? springDueDate
  const [track, setTrack] = useState(() => initialTrack(existingTeam, preselect, preselectedReviewType))

  const candidate = isEditing ? candidateFromTeam(existingTeam, pool) : findPerson(facultyOptions, selectedFacultyId)
  const memberIds = seatMemberIds(seats)
  const members = pool.filter((member) => memberIds.includes(String(member.id)))
  const composition = checkFetComposition({
    isEditing,
    members,
    leadId: seats.leadId,
    candidateDivision: candidate?.division ?? '',
  })

  const hasExistingFetTrack = isEditing || isFetTrack(candidate?.reviewType)
  const isTrackChoice = isReviewTypeEditable || !hasExistingFetTrack
  const reviewType = resolveReviewType({ isReviewTypeEditable, existingTeam, candidate, track })
  const hasStartedAdvancement = Boolean(candidate?.reviewId) && isAdvancementTrack(candidate?.reviewType)
  const needsOptIn = !isEditing
    && !hasStartedAdvancement
    && isAdvancementTrack(reviewType)
    && candidate?.wantsAdvancement !== true
  const dueDateRule = { id: 'due-date', label: 'FET packet due date is set', pass: Boolean(dueDate) }
  const optInRule = { id: 'opted-in', label: 'Candidate opted in to advancement', pass: !needsOptIn }
  const requirements = [
    ...composition.rules,
    dueDateRule,
    ...(isAdvancementTrack(reviewType) ? [optInRule] : []),
  ]
  const advancement = candidateAdvancement(candidate)
  const isAdvancementBlocked = isAdvancementTrack(reviewType) && advancement.status === 'top'
  const canSubmit = Boolean(
    candidate && dueDate && reviewType && composition.isOk && !needsOptIn && !isAdvancementBlocked,
  )

  function selectFaculty(nextId) {
    setSelectedFacultyId(nextId)
    const next = findPerson(facultyOptions, nextId)
    setTrack(defaultTrack(next?.reviewType, candidateAdvancement(next).status !== 'top'))
    setSeats((current) => clearCandidateSeat({ ...current, divisionId: '', outsideId: '' }, nextId))
  }

  function setSeat(key, value) {
    setSeats((current) => ({ ...current, [key]: value }))
  }

  function setExtra(index, value) {
    setSeats((current) => ({
      ...current,
      extraIds: current.extraIds.map((id, position) => (position === index ? value : id)),
    }))
  }

  function addExtra() {
    setSeats((current) => ({ ...current, extraIds: [...current.extraIds, ''] }))
  }

  function removeExtra(index) {
    setSeats((current) => ({
      ...current,
      extraIds: current.extraIds.filter((_, position) => position !== index),
    }))
  }

  function buildPayload() {
    const canReuseReview = isEditing || isFetTrack(candidate.reviewType)
    const reviewId = existingTeam?.reviewId || candidate.reviewId

    return {
      facultyId: Number(candidate.id),
      reviewId: canReuseReview && reviewId ? Number(reviewId) : undefined,
      reviewType: reviewTypeKey(reviewType) || 'advancement',
      dueDate,
      leadId: Number(seats.leadId),
      memberIds: memberIds.map(Number),
    }
  }

  return {
    isEditing,
    candidate,
    selectedFacultyId,
    selectFaculty,
    track,
    setTrack,
    isTrackChoice,
    reviewType,
    needsOptIn,
    advancement,
    dueDate,
    setDueDate,
    seats,
    setSeat,
    setExtra,
    addExtra,
    removeExtra,
    memberIds,
    members,
    composition,
    requirements,
    canSubmit,
    buildPayload,
  }
}

export default useFetCreateForm
