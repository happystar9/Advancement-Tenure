// The overview count leaves out faculty listed only because they are eligible for advancement and have not opted in.
function countNeedingFet(rows) {
  return (rows ?? []).filter((row) => !row.isAwaitingOptIn).length
}

export default countNeedingFet
