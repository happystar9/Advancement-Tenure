import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { ErrorBoundary } from './error-boundary.jsx'
import LoginPage from './pages/login-page.jsx'
import RequireAuth from './routing/require-auth.jsx'
import RoleLayout from './routing/role-layout.jsx'
import RolePage from './pages/role-page.jsx'
import CourseObservationsPage from './pages/course-observations-page.jsx'
import ObservationViewPage from './pages/observation-view-page.jsx'
import ComprehensiveViewPage from './pages/comprehensive-view-page.jsx'
import LetterViewPage from './pages/letter-view-page.jsx'
import ComprehensiveReviewPage from './pages/comprehensive-review-page.jsx'
import ReviewFacultyPage from './pages/review-faculty-page.jsx'
import FacultyLandingPage from './pages/faculty-landing-page.jsx'
import NotificationSettingsPage from './pages/notification-settings-page.jsx'
import LegacyRoleRedirect from './routing/legacy-role-redirect.jsx'
import OpenEmailLink from './routing/open-email-link.jsx'
import ToastProvider from './components/toast-provider.jsx'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 10_000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

function AppRoutes() {
  return (
    <BrowserRouter>
      <ErrorBoundary>
        <ToastProvider>
          <Routes>
            <Route path="/" element={<Navigate to="/login" replace />} />
            <Route path="/login" element={<LoginPage />} />
            <Route element={<RequireAuth />}>
              <Route path="/open" element={<OpenEmailLink />} />
              <Route element={<RoleLayout />}>
                <Route path="/home" element={<RolePage />} />
                <Route path="/course-observations" element={<CourseObservationsPage />} />
                <Route path="/observation-view" element={<ObservationViewPage />} />
                <Route path="/comprehensive-view" element={<ComprehensiveViewPage />} />
                <Route path="/letter-view" element={<LetterViewPage />} />
                <Route path="/comprehensive-review" element={<ComprehensiveReviewPage />} />
                <Route path="/review-faculty" element={<ReviewFacultyPage />} />
                <Route path="/facultylandingpage" element={<FacultyLandingPage />} />
                <Route path="/notification-settings" element={<NotificationSettingsPage />} />
                <Route path="/role/*" element={<LegacyRoleRedirect />} />
              </Route>
            </Route>
          </Routes>
        </ToastProvider>
      </ErrorBoundary>
    </BrowserRouter>
  )
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppRoutes />
    </QueryClientProvider>
  )
}

export default App
