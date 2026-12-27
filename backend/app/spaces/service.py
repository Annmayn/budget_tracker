from sqlmodel import Session

from app.spaces.models import Space, SpaceMember
from app.spaces.schemas import Currency


def create_space(
    session: Session, owner_id: int, name: str, main_currency: Currency
) -> Space:
    space = Space(owner_id=owner_id, name=name, main_currency=main_currency)
    session.add(space)
    session.flush()
    # The owner is a member too, so space_members alone says who can see a space.
    session.add(SpaceMember(space_id=space.id, user_id=owner_id))
    session.flush()
    return space
