from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.database import get_db
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.audit_log import AuditLogOut

router = APIRouter(prefix="/audit-logs", tags=["audit-logs"])


@router.get(
    "/",
    response_model=list[AuditLogOut],
    status_code=status.HTTP_200_OK,
    summary="List audit logs",
    description="List audit logs for administrators.",
    responses={200: {"description": "Audit logs returned"}, 403: {"description": "Admin access required"}},
)
def list_audit_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[AuditLogOut]:
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admins can view audit logs")

    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).all()
    return [AuditLogOut.model_validate(item) for item in logs]
