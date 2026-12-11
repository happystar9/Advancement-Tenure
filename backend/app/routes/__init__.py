from fastapi import APIRouter

from app.routes.academic_terms import router as academic_terms_router
from app.routes.admin import router as admin_router
from app.routes.audit_logs import router as audit_logs_router
from app.routes.auth import router as auth_router
from app.routes.docs import router as docs_router
from app.routes.dossiers import router as dossiers_router
from app.routes.faculty import router as faculty_router
from app.routes.fet_teams import router as fet_teams_router
from app.routes.notification_settings import router as notification_settings_router
from app.routes.observations import router as observations_router
from app.routes.people import router as people_router
from app.routes.reviews import router as reviews_router
from app.routes.roles import router as roles_router
from app.routes.sample_routes import router as sample_routes_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth")
api_router.include_router(roles_router, prefix="/roles")
api_router.include_router(academic_terms_router, prefix="/academic-terms")
api_router.include_router(people_router, prefix="/people")
api_router.include_router(faculty_router, prefix="/faculty")
api_router.include_router(fet_teams_router, prefix="/fet-teams")
api_router.include_router(reviews_router, prefix="/reviews")
api_router.include_router(sample_routes_router, prefix="/samples")
api_router.include_router(observations_router, prefix="/observations")
api_router.include_router(dossiers_router, prefix="/dossiers")
api_router.include_router(docs_router, prefix="/docs")
api_router.include_router(audit_logs_router, prefix="/audit-logs")
api_router.include_router(admin_router, prefix="/admin")
api_router.include_router(notification_settings_router, prefix="/notification-settings")
