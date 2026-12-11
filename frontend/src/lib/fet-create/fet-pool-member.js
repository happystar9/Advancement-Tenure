export function toPoolMember(person) {
  return {
    id: String(person.id),
    name: person.name,
    department: person.department,
    division: person.division,
    tenured: person.tenureStatus === 'Tenured',
    rank: person.rank,
    activeFetCount: Number(person.activeFetCount ?? 0),
    isAtcMember: Boolean(person.isAtcMember),
  }
}
