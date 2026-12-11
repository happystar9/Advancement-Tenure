import FormCShell from './form-c-shell.jsx'
import { FORM_C3 } from './form-c-content.js'

function FormC3(props) {
  return <FormCShell formType="c3" content={FORM_C3} {...props} />
}

export default FormC3
