from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from data.tables import UserProfileRow

# Import Models.
from models.user_profile import UserProfile


class UserProfileRepository:
    """Handle loading and saving the single UserProfile record."""

    def __init__(self, session: Session):
        self.session = session

    def get_profile(self) -> UserProfile | None:
        """Returns the stored UserProfile, or None if not set."""

        row = self.session.scalars(select(UserProfileRow).limit(1)).first()
        if row is None:
            return None

        return UserProfile(
            id=row.id,
            name=row.name,
            timezone=row.timezone,
            preferred_units=dict(row.preferred_units or {}),
            date_of_birth=row.date_of_birth,
            emergency_contact=row.emergency_contact,
            notes=row.notes,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    def save_profile(self, profile: UserProfile) -> UserProfile:
        """Insert or update the (single) UserProfile row."""

        row = self.session.scalars(select(UserProfileRow).limit(1)).first()
        now = datetime.now(UTC)

        if row is None:
            row = UserProfileRow(id=profile.id, created_at=profile.created_at)
            self.session.add(row)

        row.name = profile.name
        row.timezone = profile.timezone
        row.preferred_units = profile.preferred_units
        row.date_of_birth = profile.date_of_birth
        row.emergency_contact = profile.emergency_contact
        row.notes = profile.notes
        row.updated_at = now

        self.session.commit()
        return self.get_profile()  # type: ignore[return-value]
