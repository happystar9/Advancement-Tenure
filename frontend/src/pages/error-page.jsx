import { useNavigate } from 'react-router-dom'
import Sidebar from '../components/sidebar/sidebar.jsx'

function ErrorPage({ onReset }) {
  const navigate = useNavigate()

  function handleBackToLogin() {
    onReset()
    navigate('/login', { replace: true })
  }

  return (
    <Sidebar>
      <div className="flex min-h-[calc(100svh-8rem)] items-center justify-center px-6 py-16">
        <div className="w-full max-w-sm">
          <div className="rounded-2xl bg-white p-8 shadow-sm ring-1 ring-badger-100">
            <h1 className="mb-3 text-xl font-medium text-badger-800">
              Something went wrong
            </h1>
            <p className="mb-6 text-sm text-badger-700">
              The page hit an unexpected error. You can go back to sign in and try again.
            </p>
            <button
              type="button"
              onClick={handleBackToLogin}
              className="cursor-pointer rounded-lg bg-orange-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-orange-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-500"
            >
              Back to sign in
            </button>
          </div>
        </div>
      </div>
    </Sidebar>
  )
}

export default ErrorPage