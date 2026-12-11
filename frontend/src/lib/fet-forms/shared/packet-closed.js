// The FET packet closes once it goes to A&T or an admin ends the review early; the backend refuses edits after that.
function isTeamPacketClosed(team) {
  return Boolean(team?.isFetForward || team?.endedEarlyAt)
}

export default isTeamPacketClosed
