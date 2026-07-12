from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.database import get_db
from app.models.appointment import Appointment
from app.models.audit_log import AuditLog
from app.models.payment import Payment
from app.models.user import User
from app.schemas.payment import PaymentCreate, PaymentOut

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post(
    "/",
    response_model=PaymentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create payment",
    description="Record a payment for an appointment owned by the authenticated patient.",
    responses={201: {"description": "Payment created"}, 403: {"description": "Not authorized"}, 404: {"description": "Appointment not found"}},
)
def create_payment(
    payload: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PaymentOut:
    if current_user.role != "patient":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only patients can create payments")

    appointment = db.query(Appointment).filter(Appointment.id == payload.appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    if appointment.patient_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    existing = db.query(Payment).filter(Payment.appointment_id == appointment.id).first()
    if existing:
        return PaymentOut.model_validate(existing)

    payment = Payment(
        appointment_id=appointment.id,
        patient_id=current_user.id,
        doctor_id=appointment.doctor_id,
        amount_cents=payload.amount_cents,
        currency=payload.currency.upper(),
        provider=payload.provider,
        provider_reference=payload.provider_reference,
        receipt_url=payload.receipt_url,
    )
    audit_log = AuditLog(
        actor_id=current_user.id,
        action="payment_created",
        entity_type="payment",
        entity_id=None,
        details=f"Payment recorded for appointment {appointment.id}",
    )
    db.add(payment)
    db.add(audit_log)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing_after_race = db.query(Payment).filter(Payment.appointment_id == appointment.id).first()
        if existing_after_race:
            return PaymentOut.model_validate(existing_after_race)
        raise
    db.refresh(payment)
    return PaymentOut.model_validate(payment)


@router.get(
    "/",
    response_model=list[PaymentOut],
    status_code=status.HTTP_200_OK,
    summary="List payments",
    description="List payments visible to the authenticated user with optional filters.",
    responses={200: {"description": "Payments returned"}, 403: {"description": "Not authorized"}},
)
def list_payments(
    doctor_id: int | None = None,
    patient_id: int | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[PaymentOut]:
    query = db.query(Payment)
    if current_user.role == "patient":
        query = query.filter(Payment.patient_id == current_user.id)
    elif current_user.role == "doctor":
        query = query.filter(Payment.doctor_id == current_user.id)
    elif current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    if doctor_id is not None:
        query = query.filter(Payment.doctor_id == doctor_id)
    if patient_id is not None:
        query = query.filter(Payment.patient_id == patient_id)

    payments = query.order_by(Payment.created_at.desc()).offset(offset).limit(limit).all()
    return [PaymentOut.model_validate(item) for item in payments]
