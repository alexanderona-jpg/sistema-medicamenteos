from fastapi import APIRouter

from api.dependencies import UserProfileRepoDep
from api.schemas import UserProfileIn, UserProfileOut
from data.errors import NotFoundError
from models.user_profile import UserProfile

router = APIRouter(prefix="/profile", tags=["Perfil"])


@router.get("", response_model=UserProfileOut)
def get_profile(repo: UserProfileRepoDep):
    profile = repo.get_profile()
    if profile is None:
        raise NotFoundError("Profile not set")
    return profile


@router.put("", response_model=UserProfileOut)
def save_profile(body: UserProfileIn, repo: UserProfileRepoDep):
    return repo.save_profile(UserProfile(**body.model_dump()))
