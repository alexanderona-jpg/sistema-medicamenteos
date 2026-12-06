from fastapi import APIRouter, status

from api.dependencies import AppointmentRepoDep
from api.schemas import AppointmentIn, AppointmentOut
from data.errors import NotFoundError
from models.appointment import Appointment

router = APIRouter(prefix="/appointments", tags=["Citas"])


@router.get("", response_model=list[AppointmentOut])
def list_appointments(repo: AppointmentRepoDep):
    return repo.get_all()


@router.post("", response_model=AppointmentOut, status_code=status.HTTP_201_CREATED)
def create_appointment(body: AppointmentIn, repo: AppointmentRepoDep):
    return repo.add(Appointment(id="", **body.model_dump()))


@router.get("/{appointment_id}", response_model=AppointmentOut)
def get_appointment(appointment_id: str, repo: AppointmentRepoDep):
    appointment = repo.get_by_id(appointment_id)
    if appointment is None:
        raise NotFoundError(f"Appointment with id {appointment_id} not found")
    return appointment


@router.put("/{appointment_id}", response_model=AppointmentOut)
def update_appointment(appointment_id: str, body: AppointmentIn, repo: AppointmentRepoDep):
    return repo.update(Appointment(id=appointment_id, **body.model_dump()))


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(appointment_id: str, repo: AppointmentRepoDep):
    repo.delete(appointment_id)
