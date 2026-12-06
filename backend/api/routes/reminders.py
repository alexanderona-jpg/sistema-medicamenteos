from fastapi import APIRouter, status

from api.dependencies import ReminderRepoDep, ReminderServiceDep
from api.schemas import ReminderEventOut, ReminderIn, ReminderOut
from models.reminder import Reminder

router = APIRouter(prefix="/reminders", tags=["Recordatorios"])


# Las rutas fijas van antes de /{reminder_id} para que no se confundan con un id.
@router.get("/due", response_model=list[ReminderEventOut])
def due_reminders(service: ReminderServiceDep):
    """Recordatorios cuya hora de aviso ya llegó y la dosis aún no se ha tomado."""
    return service.get_due()


@router.get("/upcoming", response_model=list[ReminderEventOut])
def upcoming_reminders(service: ReminderServiceDep):
    return service.get_upcoming()


@router.get("/overdue", response_model=list[ReminderEventOut])
def overdue_reminders(service: ReminderServiceDep):
    return service.get_overdue()


@router.get("", response_model=list[ReminderOut])
def list_reminders(repo: ReminderRepoDep, schedule_id: str | None = None):
    return repo.get_by_schedule(schedule_id) if schedule_id else repo.get_all()


@router.post("", response_model=ReminderOut, status_code=status.HTTP_201_CREATED)
def create_reminder(body: ReminderIn, repo: ReminderRepoDep):
    return repo.add(Reminder(**body.model_dump()))


@router.get("/{reminder_id}", response_model=ReminderOut)
def get_reminder(reminder_id: str, repo: ReminderRepoDep):
    return repo.get_by_id(reminder_id)


@router.put("/{reminder_id}", response_model=ReminderOut)
def update_reminder(reminder_id: str, body: ReminderIn, repo: ReminderRepoDep):
    repo.get_by_id(reminder_id)
    return repo.update(Reminder(id=reminder_id, **body.model_dump()))


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder(reminder_id: str, repo: ReminderRepoDep):
    repo.delete(reminder_id)
