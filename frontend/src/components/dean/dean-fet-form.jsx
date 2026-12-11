import FetCreateForm from '../fet-create/fet-create-form.jsx'
import { toPoolMember } from '../../lib/fet-create/fet-pool-member.js'

function DeanFetForm({
  fet,
  editingTeam,
  createForFacultyId,
  createForReviewType,
  isReviewTypeEditable,
  onSave,
  onDelete,
  onBack,
  children,
}) {
  return (
    <div className="mx-auto w-full max-w-7xl px-6 py-6">
      <FetCreateForm
        facultyOptions={fet.facultyOptions}
        pool={fet.pool.map(toPoolMember)}
        existingTeam={editingTeam}
        preselectedFacultyId={createForFacultyId}
        preselectedReviewType={createForReviewType}
        isReviewTypeEditable={isReviewTypeEditable}
        isSaving={fet.isSaving}
        saveError={fet.saveError}
        onSave={onSave}
        onDelete={onDelete}
        onBack={onBack}
      />
      {children}
    </div>
  )
}

export default DeanFetForm
