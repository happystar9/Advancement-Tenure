import { useState } from 'react'
import { matchesAnyText } from '../../lib/table/list-helpers.js'

const EMPTY_FILTERS = { search: '', status: '', type: '' }

function matchesSearch(review, search) {
  const names = [review.candidateName, ...review.members.flatMap((member) => [member.name, member.email])]

  return matchesAnyText(names, search)
}

function matchesFilters(review, filters) {
  if (filters.status && !(review.categories ?? []).includes(filters.status)) {
    return false
  }

  if (filters.type && review.reviewType !== filters.type) {
    return false
  }

  return matchesSearch(review, filters.search)
}

function useReviewAccessFilters(reviews, initialStatus = '') {
  const [filters, setFilters] = useState({ ...EMPTY_FILTERS, status: initialStatus })

  function setFilter(key, value) {
    setFilters((current) => ({ ...current, [key]: value }))
  }

  function resetFilters() {
    setFilters(EMPTY_FILTERS)
  }

  return {
    filters,
    setFilter,
    resetFilters,
    visible: reviews.filter((review) => matchesFilters(review, filters)),
  }
}

export default useReviewAccessFilters
