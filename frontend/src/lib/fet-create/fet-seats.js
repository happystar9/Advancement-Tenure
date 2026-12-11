import { divisionGroup } from './faculty-groups.js'
import { findLead } from '../table/fet-roster.js'

export const EMPTY_SEATS = { leadId: '', divisionId: '', outsideId: '', extraIds: [] }

export function seatMemberIds(seats) {
  const ids = [seats.leadId, seats.divisionId, seats.outsideId, ...seats.extraIds]
    .filter(Boolean)
    .map(String)

  return [...new Set(ids)]
}

export function filledRequiredSeats(seats) {
  return [seats.leadId, seats.divisionId, seats.outsideId].filter(Boolean).length
}

export function seatsFromRoster(roster, candidate) {
  if (!roster?.length) {
    return EMPTY_SEATS
  }

  const lead = findLead({ roster })
  const others = roster.filter((member) => member !== lead)
  const sameDivision = others.find((member) => member.division === candidate.division)
  const outside = others.find(
    (member) => member !== sameDivision && member.division !== candidate.division,
  )
  const extras = others.filter((member) => member !== sameDivision && member !== outside)

  return {
    leadId: lead ? String(lead.id) : '',
    divisionId: sameDivision ? String(sameDivision.id) : '',
    outsideId: outside ? String(outside.id) : '',
    extraIds: extras.map((member) => String(member.id)),
  }
}

function takenByOtherSeats(seats, ownValue) {
  const taken = new Set(seatMemberIds(seats))
  taken.delete(String(ownValue ?? ''))

  return taken
}

const MEMBER_GROUPS = ['Same department', 'Same division', 'Other divisions']

// Groups members by how close they are to the candidate, so the list reads department first, then division.
function memberRelation(member, candidate) {
  if (!candidate?.division) {
    return ''
  }

  if (candidate.department && member.department === candidate.department) {
    return MEMBER_GROUPS[0]
  }

  return member.division === candidate.division ? MEMBER_GROUPS[1] : MEMBER_GROUPS[2]
}

// The seat list heading: how the member relates to the candidate, then their division. Departments stack under it.
export function memberGroup(member, candidate) {
  const relation = memberRelation(member, candidate)

  if (!relation) {
    return ''
  }

  return [relation, member.division].filter(Boolean).join(' · ')
}

function sortByMemberGroup(members, candidate) {
  const rank = (member) => MEMBER_GROUPS.indexOf(memberRelation(member, candidate))

  return [...members].sort((first, second) => (
    rank(first) - rank(second) || divisionGroup(first).localeCompare(divisionGroup(second))
  ))
}

export function seatOptions({ pool, seats, candidate, seatKind, ownValue }) {
  const taken = takenByOtherSeats(seats, ownValue)

  const options = pool.filter((member) => {
    if (String(member.id) === String(candidate?.id ?? '') || taken.has(String(member.id))) {
      return false
    }

    if (seatKind === 'lead') {
      return member.tenured && member.division === candidate?.division && !member.isAtcMember
    }

    if (seatKind === 'division') {
      return member.division === candidate?.division
    }

    if (seatKind === 'outside') {
      return member.division !== candidate?.division
    }

    return true
  })

  return sortByMemberGroup(options, candidate)
}
