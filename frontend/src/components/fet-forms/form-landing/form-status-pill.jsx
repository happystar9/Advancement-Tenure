import Pill from '../../pill.jsx'
import { formStatusLabel } from '../../../lib/fet-forms/shared/form-review-helpers.js'

function FormStatusPill({ record }) {
  const isDraft = record?.status !== 'submitted'

  return (
    <Pill size="md" tone={isDraft ? 'yellow' : 'greenSoft'}>
      {formStatusLabel(record)}
    </Pill>
  )
}

export default FormStatusPill
