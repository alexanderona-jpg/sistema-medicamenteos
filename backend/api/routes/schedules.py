from fastapi import APIRouter, status

from api.dependencies import ScheduleRepoDep
from api.schemas import ScheduleIn, ScheduleOut
from models.schedule import Schedule

router = APIRouter(prefix="/schedules", tags=["Horarios"])


@router.get("", response_model=list[ScheduleOut])
def list_schedules(repo: ScheduleRepoDep):
    return repo.get_all()


@router.post("", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
def create_schedule(body: ScheduleIn, repo: ScheduleRepoDep):
    return repo.add(Schedule(id="", **body.model_dump()))


@router.get("/{schedule_id}", response_model=ScheduleOut)
def get_schedule(schedule_id: str, repo: ScheduleRepoDep):
    return repo.get_by_id(schedule_id)


@router.put("/{schedule_id}", response_model=ScheduleOut)
def update_schedule(schedule_id: str, body: ScheduleIn, repo: ScheduleRepoDep):
    current = repo.get_by_id(schedule_id)
    repo.update(Schedule(id=schedule_id, created_at=current.created_at, **body.model_dump()))
    return repo.get_by_id(schedule_id)


@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule(schedule_id: str, repo: ScheduleRepoDep):
    repo.delete(schedule_id)
