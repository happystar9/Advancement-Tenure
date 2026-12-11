function ProvostAccessFlag({ review }) {
  if (!review.isOpenAfterProvost) {
    return null
  }

  const sentOn = new Date(review.sentToProvostAt).toLocaleDateString()
  const openNames = review.members.filter((member) => member.isOpen).map((member) => member.name)

  return (
    <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-800">
      <span className="font-semibold">Flagged: </span>
      this packet was sent to the Provost on {sentOn}, but {openNames.join(', ')} can still open the dossier.
      FET access normally ends when the packet is sent. If you did not give them access again on purpose,
      use Revoke access below.
    </p>
  )
}

export default ProvostAccessFlag
