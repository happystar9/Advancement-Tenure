import { PromptTextarea, RequiredMark } from '../form-fields.jsx'

function TextArea({
  label,
  value = "",
  isReadOnly = false,
  isRequired = false,
  isInvalid = false,
  inputId,
  onChange,
}) {
  return (
    <label className="block p-4 text-xs italic text-gray-500">
      <span>
        {label}
        <RequiredMark isRequired={isRequired} />
      </span>
      <PromptTextarea
        inputId={inputId}
        value={value}
        isReadOnly={isReadOnly}
        isRequired={isRequired}
        isInvalid={isInvalid}
        onChange={onChange}
        className="mt-2 w-full not-italic"
      />
      {isInvalid ? <span className="mt-1 block not-italic font-normal text-red-700">Required</span> : null}
    </label>
  );
}

export default TextArea
