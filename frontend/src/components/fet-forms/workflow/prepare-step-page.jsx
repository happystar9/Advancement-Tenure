import { useNavigate } from 'react-router-dom'
import FormMenuButton from './form-menu-button.jsx'
import ReviewSamplesButton from '../faculty-review/review-samples-button.jsx'
import PREPARE_COMPREHENSIVE from '../../../lib/fet-forms/prepare-comprehensive.js'
import PREPARE_OBSERVATION from '../../../lib/fet-forms/prepare-observation.js'
import useSharedSamples from '../../../hooks/samples/use-shared-samples.js'

const ACTION_BUTTON =
  'flex min-h-16 w-full cursor-pointer items-center justify-center rounded-2xl border-2 border-badger-200 bg-white px-4 py-3 text-center text-sm font-semibold text-badger-800 shadow-sm transition hover:border-badger-500 hover:bg-badger-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500'

function prepareContent(activeTile) {
  return activeTile === 'faculty' ? PREPARE_OBSERVATION : PREPARE_COMPREHENSIVE
}

function PrepareStep({ step }) {
  if (typeof step === 'string') {
    return <li>{step}</li>
  }

  return (
    <li>
      {step.text}
      <ul className="mt-1 list-disc pl-5">
        {step.items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </li>
  )
}

function PrepareSteps({ summary, steps }) {
  return (
    <div className="min-w-0 flex-1">
      <p className="mb-6 text-sm leading-6 text-gray-600">{summary}</p>
      <p className="text-base font-semibold text-badger-800">It is recommended that you:</p>
      <ol className="mt-3 grid list-decimal gap-2 pl-5 text-sm leading-6 text-gray-700">
        {steps.map((step) => (
          <PrepareStep key={step.text ?? step} step={step} />
        ))}
      </ol>
    </div>
  )
}

function FormButton({ content, openSample }) {
  if (content.forms) {
    return (
      <FormMenuButton
        label={content.formLabel}
        forms={content.forms}
        onOpen={openSample}
        className={ACTION_BUTTON}
      />
    )
  }

  return (
    <button type="button" onClick={() => openSample(content.formId)} className={ACTION_BUTTON}>
      {content.formLabel}
    </button>
  )
}

// onViewDossier, onViewObservations and onOpenNextStep replace the FET pages for viewers who are not on the team.
function PrepareStepPage({
  activeTile,
  team,
  dossierPath,
  observationsPath,
  nextStepPath,
  onViewDossier,
  onViewObservations,
  onOpenNextStep,
}) {
  const navigate = useNavigate()
  const { openReviewSample } = useSharedSamples()
  const content = prepareContent(activeTile)
  const reviewId = team ? String(team.reviewId) : ''

  function openSample(sampleId) {
    openReviewSample(reviewId, sampleId)
  }

  function openNextStep() {
    if (onOpenNextStep) {
      onOpenNextStep(content.nextStep.id)
      return
    }

    navigate(nextStepPath)
  }

  return (
    <section
      aria-label={content.title}
      className="rounded-3xl border-2 border-badger-100 bg-white p-6 shadow-sm sm:p-10"
    >
      <h2 className="sr-only">{content.title}</h2>
      <div className="flex flex-col gap-8 md:flex-row md:items-center md:justify-between">
        <PrepareSteps summary={content.summary} steps={content.steps(team)} />
        <div className="grid w-full gap-5 md:w-60 md:shrink-0">
          <button type="button" onClick={onViewDossier ?? (() => navigate(dossierPath))} className={ACTION_BUTTON}>
            View Dossier
          </button>
          {content.hasObservationsLink ? (
            <button type="button" onClick={onViewObservations ?? (() => navigate(observationsPath))} className={ACTION_BUTTON}>
              View Course Observations
            </button>
          ) : null}
          <ReviewSamplesButton
            title={content.sampleTitle}
            samples={content.samples}
            onOpen={openSample}
            label={content.sampleLabel}
            className={ACTION_BUTTON}
          />
          <FormButton content={content} openSample={openSample} />
          <button type="button" onClick={openNextStep} className={ACTION_BUTTON}>
            {content.nextStep.label}
          </button>
        </div>
      </div>
    </section>
  )
}

export default PrepareStepPage
