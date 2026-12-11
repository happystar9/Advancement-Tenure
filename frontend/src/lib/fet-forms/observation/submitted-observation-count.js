// How many course observations count toward the final packet: only submitted ones, never drafts.
// Accepts the observations response ({ observations: [...] }) or a plain list.
function submittedObservationCount(observations) {
  const list = Array.isArray(observations) ? observations : observations?.observations ?? []

  return list.filter((item) => item?.status === 'submitted').length
}

export default submittedObservationCount
