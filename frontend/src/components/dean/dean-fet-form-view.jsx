import DeanFetForm from './dean-fet-form.jsx'

function DeanFetFormView({ form, children, ...props }) {
  return (
    <DeanFetForm
      fet={form.fet}
      editingTeam={form.editingTeam}
      createForFacultyId={form.createForFacultyId}
      createForReviewType={form.createForReviewType}
      onSave={form.handleSave}
      onBack={form.closeForm}
      {...props}
    >
      {children}
    </DeanFetForm>
  )
}

export default DeanFetFormView
