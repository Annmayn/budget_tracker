from collections.abc import Sequence

from sqlmodel import Session, select

from app.db import utc_now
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


def find_member_space(session: Session, space_id: int, user_id: int) -> Space | None:
    return session.exec(
        select(Space)
        .join(SpaceMember)
        .where(Space.id == space_id, SpaceMember.user_id == user_id)
    ).one_or_none()


def list_spaces(session: Session, user_id: int) -> Sequence[Space]:
    """The spaces the user is a member of, oldest first."""
    return session.exec(
        select(Space)
        .join(SpaceMember)
        .where(SpaceMember.user_id == user_id)
        .order_by(Space.created_at, Space.id)
    ).all()


def set_archived(session: Session, space: Space, archived: bool) -> None:
    if not archived:
        space.archived_at = None
    elif space.archived_at is None:
        # Archiving again keeps the first date.
        space.archived_at = utc_now()
    session.add(space)
    session.flush()
