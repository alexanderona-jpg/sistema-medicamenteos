"""Funciones de seguridad: hash de secretos y tokens de sesión.

Las contraseñas y las respuestas de seguridad NO se cifran: se les calcula un
hash con Argon2. Un cifrado se puede revertir con la clave; un hash no, así
que ni el equipo ni alguien que robe la base de datos puede leerlas. Argon2
además agrega una "sal" aleatoria a cada hash, por eso dos personas con la
misma contraseña quedan con hashes distintos.
"""

from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from config import settings

_hasher = PasswordHasher()
_ALGORITHM = "HS256"


def hash_secret(value: str) -> str:
    """Devuelve el hash Argon2 de una contraseña o respuesta."""

    return _hasher.hash(value)


def verify_secret(hashed: str, value: str) -> bool:
    """True si el valor escrito corresponde al hash guardado."""

    try:
        return _hasher.verify(hashed, value)
    except (VerificationError, InvalidHashError):
        return False


def create_token(user_id: str) -> str:
    """Crea el token de sesión (JWT firmado) que el cliente envía en cada petición."""

    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "iat": now,
        "exp": now + timedelta(minutes=settings.token_minutes),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=_ALGORITHM)


def read_token(token: str) -> str | None:
    """Devuelve el id de usuario del token, o None si es inválido o ya venció."""

    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[_ALGORITHM])
    except jwt.PyJWTError:
        return None
    return payload.get("sub")
