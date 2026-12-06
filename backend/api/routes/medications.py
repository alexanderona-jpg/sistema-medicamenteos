from fastapi import APIRouter, status

from api.dependencies import MedicationRepoDep, ScheduleRepoDep
from api.schemas import MedicationIn, MedicationOut, ScheduleOut
from models.medication import Medication

router = APIRouter(prefix="/medications", tags=["Medicamentos"])


@router.get("", response_model=list[MedicationOut])
def list_medications(repo: MedicationRepoDep):
    return repo.get_all()


@router.post("", response_model=MedicationOut, status_code=status.HTTP_201_CREATED)
def create_medication(body: MedicationIn, repo: MedicationRepoDep):
    return repo.add(Medication(**body.model_dump()))


@router.get("/{medication_id}", response_model=MedicationOut)
def get_medication(medication_id: str, repo: MedicationRepoDep):
    return repo.get_by_id(medication_id)


@router.put("/{medication_id}", response_model=MedicationOut)
def update_medication(medication_id: str, body: MedicationIn, repo: MedicationRepoDep):
    current = repo.get_by_id(medication_id)
    updated = Medication(
        id=medication_id, created_at=current.created_at, **body.model_dump()
    )
    return repo.update(updated)


@router.delete("/{medication_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_medication(medication_id: str, repo: MedicationRepoDep):
    repo.delete(medication_id)


@router.get("/{medication_id}/schedules", response_model=list[ScheduleOut])
def list_medication_schedules(medication_id: str, repo: ScheduleRepoDep):
    return repo.get_by_medication(medication_id)


@router.delete("/{medication_id}/schedules", status_code=status.HTTP_204_NO_CONTENT)
def delete_medication_schedules(medication_id: str, repo: ScheduleRepoDep):
    repo.delete_by_medication(medication_id)
