import { ADVANCEMENT_TRACKS, FET_REVIEW_TYPES, REVIEW_LABELS, reviewTypeKey } from '../review-types.js'
import { targetRankFor } from '../dossier/review-label.js'

const TOP_RANK = 'Professor'

export const FET_TRACKS = [
  'Advancement',
  'Tenure',
  'Interim',
  'Advancement + Tenure',
  'Advancement + Interim',
]

export function isFetTrack(reviewType) {
  return FET_REVIEW_TYPES.has(reviewTypeKey(reviewType))
}

export function defaultTrack(reviewType, canAdvance = true) {
  const track = isFetTrack(reviewType) ? REVIEW_LABELS[reviewTypeKey(reviewType)] : 'Advancement'

  return !canAdvance && isAdvancementTrack(track) ? 'Tenure' : track
}

export function isAdvancementTrack(reviewType) {
  return ADVANCEMENT_TRACKS.includes(reviewTypeKey(reviewType))
}

export function advancementTarget({ rank, storedTargetRank }) {
  const currentRank = String(rank ?? '').trim()

  if (storedTargetRank) {
    return { status: 'target', rank: storedTargetRank }
  }

  if (currentRank === TOP_RANK) {
    return { status: 'top', rank: TOP_RANK }
  }

  const nextRank = targetRankFor(currentRank)

  return nextRank ? { status: 'target', rank: nextRank } : { status: 'unknown', rank: '' }
}

export function candidateAdvancement(candidate) {
  return advancementTarget({ rank: candidate?.rank, storedTargetRank: candidate?.targetRank })
}
