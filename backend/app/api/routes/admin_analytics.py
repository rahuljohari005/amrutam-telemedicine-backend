from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.database import get_db
from app.models.appointment import Appointment
from app.models.consultation import Consultation
from app.models.payment import Payment
from app.models.prescription import Prescription
from app.models.user import User
from app.schemas.admin_analytics import (
    AdminAnalyticsSummaryOut,
    AppointmentAnalyticsOut,
    ConsultationAnalyticsOut,
    PaymentAnalyticsOut,
    PrescriptionAnalyticsOut,
    UserAnalyticsOut,
)

router = APIRouter(prefix="/admin/analytics", tags=["admin-analytics"])


@router.get(
    "/summary",
    response_model=AdminAnalyticsSummaryOut,
    status_code=status.HTTP_200_OK,
    summary="Get admin analytics summary",
    description="Return aggregate user, appointment, consultation, prescription, and payment metrics.",
    responses={200: {"description": "Analytics summary returned"}, 403: {"description": "Admin access required"}},
)
def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AdminAnalyticsSummaryOut:
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admins can view analytics")

    user_counts = {
        "total": db.query(func.count(User.id)).scalar() or 0,
        "admins": db.query(func.count(User.id)).filter(User.role == "admin").scalar() or 0,
        "doctors": db.query(func.count(User.id)).filter(User.role == "doctor").scalar() or 0,
        "patients": db.query(func.count(User.id)).filter(User.role == "patient").scalar() or 0,
    }

    appointment_counts = {
        "total": db.query(func.count(Appointment.id)).scalar() or 0,
        "scheduled": db.query(func.count(Appointment.id)).filter(Appointment.status == "scheduled").scalar() or 0,
        "completed": db.query(func.count(Appointment.id)).filter(Appointment.status == "completed").scalar() or 0,
        "cancelled": db.query(func.count(Appointment.id)).filter(Appointment.status == "cancelled").scalar() or 0,
    }

    consultation_counts = {
        "total": db.query(func.count(Consultation.id)).scalar() or 0,
        "scheduled": db.query(func.count(Consultation.id)).filter(Consultation.status == "scheduled").scalar() or 0,
        "completed": db.query(func.count(Consultation.id)).filter(Consultation.status == "completed").scalar() or 0,
        "cancelled": db.query(func.count(Consultation.id)).filter(Consultation.status == "cancelled").scalar() or 0,
    }

    prescription_counts = {
        "total": db.query(func.count(Prescription.id)).scalar() or 0,
    }

    payment_counts = {
        "total": db.query(func.count(Payment.id)).scalar() or 0,
        "captured": db.query(func.count(Payment.id)).filter(Payment.status == "captured").scalar() or 0,
        "pending": db.query(func.count(Payment.id)).filter(Payment.status == "pending").scalar() or 0,
        "failed": db.query(func.count(Payment.id)).filter(Payment.status == "failed").scalar() or 0,
    }

    return AdminAnalyticsSummaryOut(
        users=UserAnalyticsOut(**user_counts),
        appointments=AppointmentAnalyticsOut(**appointment_counts),
        consultations=ConsultationAnalyticsOut(**consultation_counts),
        payments=PaymentAnalyticsOut(**payment_counts),
        prescriptions=PrescriptionAnalyticsOut(**prescription_counts),
    )
