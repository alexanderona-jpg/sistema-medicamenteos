"""Reglas de pertenencia: cada usuario solo ve y modifica sus propios datos.

Los medicamentos y las citas guardan directamente a su dueño (user_id).
Los horarios, recordatorios y tomas pertenecen a un medicamento, así que su
dueño es el del medicamento.
"""

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from data.errors import NotFoundError
from data.tables import MedicationRow


def owned_medication_ids(user_id: str) -> Select:
    """Subconsulta con los ids de los medicamentos del usuario."""

    return select(MedicationRow.id).where(MedicationRow.user_id == user_id)


def require_owned_medication(session: Session, user_id: str, medication_id: str) -> None:
    """Lanza NotFoundError si el medicamento no existe o es de otro usuario.

    Se responde "no encontrado" en ambos casos para no revelar que el
    medicamento existe en la cuenta de otra persona.
    """

    found = session.scalar(
        select(MedicationRow.id).where(
            MedicationRow.id == medication_id, MedicationRow.user_id == user_id
        )
    )
    if found is None:
        raise NotFoundError(f"medication with id {medication_id} not found")
