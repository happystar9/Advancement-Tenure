import FormCShell from './form-c-shell.jsx'
import { FORM_C1 } from './form-c-content.js'

function FormC1(props) {
  return <FormCShell formType="c1" content={FORM_C1} {...props} />
}

export default FormC1
