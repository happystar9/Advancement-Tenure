import { isAdvancementTrack } from '../../lib/fet-create/fet-review-track.js'

function FetTargetRank({ reviewType, advancement }) {
  if (!isAdvancementTrack(reviewType)) {
    return null
  }

  if (advancement.status === 'target') {
    return <span className="text-sm font-semibold text-badger-800">to {advancement.rank}</span>
  }

  if (advancement.status === 'top') {
    return <span className="text-sm font-semibold text-red-700">already {advancement.rank}, no higher rank</span>
  }

  return <span className="text-sm font-semibold text-amber-700">current rank unknown</span>
}

export default FetTargetRank
