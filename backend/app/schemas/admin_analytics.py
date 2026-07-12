from pydantic import BaseModel, ConfigDict


class UserAnalyticsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: int
    admins: int
    doctors: int
    patients: int


class AppointmentAnalyticsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: int
    scheduled: int
    completed: int
    cancelled: int


class ConsultationAnalyticsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: int
    scheduled: int
    completed: int
    cancelled: int


class PrescriptionAnalyticsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: int


class PaymentAnalyticsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: int
    captured: int
    pending: int
    failed: int


class AdminAnalyticsSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    users: UserAnalyticsOut
    appointments: AppointmentAnalyticsOut
    consultations: ConsultationAnalyticsOut
    payments: PaymentAnalyticsOut
    prescriptions: PrescriptionAnalyticsOut
