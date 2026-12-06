from datetime import UTC, datetime

from fastapi import APIRouter, status

from api.dependencies import IntakeLogRepoDep
from api.schemas import IntakeLogIn, IntakeLogOut
from models.intake_log import IntakeLog

router = APIRouter(prefix="/intake-logs", tags=["Registro de tomas"])


def _to_model(body: IntakeLogIn, **extra) -> IntakeLog:
    data = body.model_dump()
    data["taken_time"] = data["taken_time"] or datetime.now(UTC)
    return IntakeLog(**data, **extra)


@router.get("", response_model=list[IntakeLogOut])
def list_intake_logs(repo: IntakeLogRepoDep, medication_id: str | None = None):
    return repo.get_by_medication(medication_id) if medication_id else repo.get_all()


@router.post("", response_model=IntakeLogOut, status_code=status.HTTP_201_CREATED)
def create_intake_log(body: IntakeLogIn, repo: IntakeLogRepoDep):
    return repo.add(_to_model(body))


@router.get("/{log_id}", response_model=IntakeLogOut)
def get_intake_log(log_id: str, repo: IntakeLogRepoDep):
    return repo.get_by_id(log_id)


@router.put("/{log_id}", response_model=IntakeLogOut)
def update_intake_log(log_id: str, body: IntakeLogIn, repo: IntakeLogRepoDep):
    current = repo.get_by_id(log_id)
    return repo.update(_to_model(body, id=log_id, created_at=current.created_at))


@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_intake_log(log_id: str, repo: IntakeLogRepoDep):
    repo.delete(log_id)
