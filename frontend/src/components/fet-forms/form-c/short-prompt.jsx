import { PromptTextarea, RequiredMark } from '../form-fields.jsx'

function ShortPrompt({
  title,
  value = "",
  isReadOnly = false,
  isRequired = false,
  isInvalid = false,
  inputId,
  onChange,
}) {
  return (
    <section className="overflow-hidden rounded-xl border border-badger-200">
      <h3 className="bg-badger-50 px-4 py-3 text-sm font-semibold text-badger-800">
        {title}
        <RequiredMark isRequired={isRequired} />
      </h3>
      <PromptTextarea
        inputId={inputId}
        value={value}
        isReadOnly={isReadOnly}
        isRequired={isRequired}
        isInvalid={isInvalid}
        onChange={onChange}
        className="m-4 w-[calc(100%-2rem)]"
      />
      {isInvalid ? (
        <p className="px-4 pb-3 text-xs font-normal text-red-700">Required</p>
      ) : null}
    </section>
  );
}

export default ShortPrompt
