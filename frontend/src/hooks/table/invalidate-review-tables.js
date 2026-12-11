const REVIEW_TABLE_KEYS = [['table-data'], ['fet-teams']]

// Refreshes the review tables and FET team lists, plus any extra query keys the caller names.
function invalidateReviewTables(client, extraKeys = []) {
  return Promise.all([...REVIEW_TABLE_KEYS, ...extraKeys].map((queryKey) =>
    client.invalidateQueries({ queryKey })))
}

export default invalidateReviewTables
