export function teamCountLabel(person, rosterIds = []) {
  const count = Number(person?.activeFetCount ?? 0)
  const noun = count === 1 ? 'team' : 'teams'
  const isOnThisTeam = rosterIds.includes(String(person?.id))

  return isOnThisTeam ? `Currently on ${count} ${noun} (incl. this one)` : `Currently on ${count} ${noun}`
}
