from fastapi import APIRouter
from app.repositories.report import ReportRepository
from app.utils.errors import handle_pg_error

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/appointments-detail")
def report_appointments_detail():
    try:
        return ReportRepository.get_appointments_detail()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/pets-without-appointments")
def report_pets_without_appointments():
    try:
        return ReportRepository.get_pets_without_appointments()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/appointments-by-veterinarian")
def report_appointments_by_veterinarian():
    try:
        return ReportRepository.get_appointments_by_veterinarian()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/frequent-clients")
def report_frequent_clients():
    try:
        return ReportRepository.get_frequent_clients()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/high-value-appointments")
def report_high_value_appointments():
    try:
        return ReportRepository.get_high_value_appointments()
    except Exception as exc:
        raise handle_pg_error(exc)