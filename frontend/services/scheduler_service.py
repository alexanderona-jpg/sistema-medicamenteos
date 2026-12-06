# Used to run the scheduler in the background.
import threading

# Provide the sleep() function for the minute by minute loop.
import time

from api_client.client import ApiError, ReminderApi
from services.notification_service import NotificationService


class SchedulerService:
    """
    Background scheduler that asks the backend for due reminders every minute
    and triggers notifications. The reminder logic now lives in the API
    (GET /reminders/due); this class only polls and notifies.
    """

    def __init__(self, notifier: NotificationService, reminder_api: ReminderApi):
        """Set up the object with the notifier and the reminders API client."""

        self.notifier = notifier
        self.reminder_api = reminder_api
        # Engine starts inactive. (False)
        self.running = False
        # Background thread placeholder.
        self.thread = None

    def start(self):
        """Starts the background scheduler loop."""

        # Prevent duplicate worker threads.
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

    def stop(self):
        """Stops the scheduler loop."""

        self.running = False

    def _run_loop(self):
        """Continuously check for and handle due reminders."""

        while self.running:
            try:
                due_events = self.reminder_api.get_due()
            except ApiError:
                # If the API is temporarily down, try again next minute.
                due_events = []

            for event in due_events:
                self.notifier.send_notification(event)

            # Sleep until the next minute
            time.sleep(60)
