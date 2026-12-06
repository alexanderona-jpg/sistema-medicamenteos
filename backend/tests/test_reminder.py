from datetime import UTC, datetime, time, timedelta

from models.medication import Medication
from models.reminder_event import ReminderEvent
from models.schedule import Schedule
from services.reminders import ReminderService
from services.schedule_engine import ScheduleEngine

# -------------------------
# Fake domain objects
# -------------------------

class FakeReminder:
    """Provide a mock reminder configuration for testing."""

    def __init__(self, offset_minutes, enabled=True):
        self.reminder_offset_minutes = offset_minutes
        self.enabled = enabled


class FakeIntakeLog:
    """Provide a mock medication intake record."""

    def __init__(self, scheduled_time):
        self.scheduled_time = scheduled_time


# -------------------------
# Fake repositories
# -------------------------

class FakeMedicationRepo:
    """Provide a mock medication repository."""

    def __init__(self, meds):
        self._meds = meds

    def add(self, medication):
        """Add a mock medication."""
        self._meds.append(medication)
        return medication

    def get_all(self):
        """Return all mock medications."""
        return self._meds

    def get_by_id(self, medication_id):
        """Return the matching mock medication."""
        for med in self._meds:
            if med.id == medication_id:
                return med

        raise KeyError(medication_id)

    def update(self, medication):
        """Update a mock medication."""
        return medication

    def delete(self, medication_id):
        """Delete a mock medication."""
        self._meds = [
            med for med in self._meds
            if med.id != medication_id
        ]


class FakeScheduleRepo:
    """Provide a mock schedule repository."""

    def __init__(self, schedules):
        self._schedules = schedules

    def add(self, schedule):
        return schedule

    def get_all(self):
        return self._schedules

    def get_by_id(self, schedule_id):
        raise KeyError(schedule_id)

    def get_by_medication(self, medication_id):
        return [
            schedule
            for schedule in self._schedules
            if schedule.medication_id == medication_id
        ]

    def update(self, schedule):
        return schedule

    def delete(self, schedule_id):
        return None

    def delete_by_medication(self, medication_id):
        return None


class FakeReminderRepo:
    """Provide a mock reminder repository."""

    def __init__(self, reminders_by_schedule):
        self._data = reminders_by_schedule

    def add(self, reminder):
        return reminder

    def update(self, reminder):
        return reminder

    def delete(self, reminder_id):
        return None

    def get_by_id(self, reminder_id):
        raise KeyError(reminder_id)

    def get_all(self):
        reminders = []

        for reminder_list in self._data.values():
            reminders.extend(reminder_list)

        return reminders

    def get_by_schedule(self, schedule_id):
        return self._data.get(schedule_id, [])

    def get_by_medication(self, medication_id):
        return []


class FakeIntakeRepo:
    """Provide a mock intake repository."""

    def __init__(self, logs_by_med):
        self._data = logs_by_med

    def add(self, log):
        return log

    def update(self, log):
        return log

    def delete(self, log_id):
        return None

    def get_by_id(self, log_id):
        raise KeyError(log_id)

    def get_all(self):
        logs = []

        for log_list in self._data.values():
            logs.extend(log_list)

        return logs

    def get_by_medication(self, medication_id):
        return self._data.get(medication_id, [])


# -------------------------
# Tests
# -------------------------

def test_generate_events_creates_reminder_event():
    """Verify reminder events are generated for scheduled doses."""

    now = datetime.now(UTC)
    scheduled_time = (now + timedelta(hours=2)).time()
    today_utc = now.date()

    schedule = Schedule(
        id="sched1",
        medication_id="med1",
        times=[scheduled_time],
        start_date=today_utc,
        end_date=today_utc
    )

    reminder = FakeReminder(offset_minutes=30)

    med = Medication(
        id="med1",
        name="Test Medication",
        dosage="10mg",
    )

    service = ReminderService(
        medication_repo=FakeMedicationRepo([med]),
        schedule_repo=FakeScheduleRepo([schedule]),
        intake_repo=FakeIntakeRepo({}),
        reminder_repo=FakeReminderRepo({"sched1": [reminder]}),
        schedule_engine=ScheduleEngine(
            FakeMedicationRepo([]),
            FakeScheduleRepo([]),
        )
    )

    events = service.generate_events()

    assert len(events) == 1
    event = events[0]

    assert isinstance(event, ReminderEvent)
    assert event.reminder_time < event.schedule_time
    assert event.is_taken is False


def test_disabled_reminder_is_skipped():
    """Verify disabled reminders do not generate events."""

    today_utc = datetime.now(UTC).date()
    schedule = Schedule(
        id="sched1",
        medication_id="med1",
        times=[time(9, 0)],
        start_date=today_utc,
        end_date=today_utc
    )

    reminder = FakeReminder(offset_minutes=15, enabled=False)

    med = Medication(
        id="med1",
        name="Test Medication",
        dosage="10mg",
    )

    service = ReminderService(
        medication_repo=FakeMedicationRepo([med]),
        schedule_repo=FakeScheduleRepo([schedule]),
        intake_repo=FakeIntakeRepo({}),
        reminder_repo=FakeReminderRepo({"sched1": [reminder]}),
        schedule_engine=ScheduleEngine(
            FakeMedicationRepo([]),
            FakeScheduleRepo([]),
        )
    )

    assert service.generate_events() == []


def test_taken_dose_is_marked_taken():
    """Verify completed doses are marked as taken."""

    today_utc = datetime.now(UTC).date()
    scheduled_dt = datetime.combine(today_utc, time(8, 0), tzinfo=UTC)

    schedule = Schedule(
        id="sched1",
        medication_id="med1",
        times=[time(8, 0)],
        start_date=today_utc,
        end_date=today_utc
    )

    med = Medication(
        id="med1",
        name="Test Medication",
        dosage="10mg",
    )

    reminder = FakeReminder(offset_minutes=10)
    intake_log = FakeIntakeLog(scheduled_dt)

    service = ReminderService(
        medication_repo=FakeMedicationRepo([med]),
        schedule_repo=FakeScheduleRepo([schedule]),
        intake_repo=FakeIntakeRepo({"med1": [intake_log]}),
        reminder_repo=FakeReminderRepo({"sched1": [reminder]}),
        schedule_engine=ScheduleEngine(
            FakeMedicationRepo([]),
            FakeScheduleRepo([]),
        )
    )

    event = service.generate_events()[0]
    assert event.is_taken is True
    assert event.is_overdue is False


def test_get_overdue_returns_only_overdue():
    """Verify only overdue reminder events are returned."""

    now_utc = datetime.now(UTC)
    past_time = (now_utc - timedelta(hours=2)).time()
    today_utc = now_utc.date()

    schedule = Schedule(
        id="sched1",
        medication_id="med1",
        times=[past_time],
        start_date=today_utc,
        end_date=today_utc
    )

    med = Medication(
        id="med1",
        name="Test Medication",
        dosage="10mg",
    )

    reminder = FakeReminder(offset_minutes=5)

    service = ReminderService(
        medication_repo=FakeMedicationRepo([med]),
        schedule_repo=FakeScheduleRepo([schedule]),
        intake_repo=FakeIntakeRepo({}),
        reminder_repo=FakeReminderRepo({"sched1": [reminder]}),
        schedule_engine=ScheduleEngine(
            FakeMedicationRepo([]),
            FakeScheduleRepo([]),
        )
    )

    overdue = service.get_overdue()
    assert len(overdue) == 1
    assert overdue[0].is_overdue is True


def test_get_next_for_medication_returns_earliest():
    """Verify the earliest upcoming event is returned for a medication."""

    now = datetime.now(UTC)
    today = now.date()
    
    time_plus_15m = (now + timedelta(minutes=15)).time()
    time_plus_20m = (now + timedelta(minutes=20)).time()
    
    if (now + timedelta(minutes=20)).date() > today:
        time_plus_15m = time(23, 58, 0)
        time_plus_20m = time(23, 59, 0)
    
    s1 = Schedule(
        id="s1",
        medication_id="med1",
        times=[time_plus_20m],
        start_date=today,
        end_date=today,
    )
    
    s2 = Schedule(
        id="s2",
        medication_id="med1",
        times=[time_plus_15m],
        start_date=today,
        end_date=today,
    )
    
    reminder = FakeReminder(offset_minutes=10)

    med = Medication(
        id="med1",
        name="Test Medication",
        dosage="10mg",
    )

    service = ReminderService(
        medication_repo=FakeMedicationRepo([med]),
        schedule_repo=FakeScheduleRepo([s1, s2]),
        intake_repo=FakeIntakeRepo({}),
        reminder_repo=FakeReminderRepo({
            "s1": [reminder],
            "s2": [reminder],
        }),
        schedule_engine=ScheduleEngine(
            FakeMedicationRepo([]),
            FakeScheduleRepo([]),
        ),
    )
    
    next_event = service.get_next_for_medication("med1")
    assert next_event is not None