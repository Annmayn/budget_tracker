from collections.abc import Sequence

from sqlmodel import Session, select

from app.categories.service import add_default_categories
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
    add_default_categories(session, space.id)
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


def archive_space(session: Session, space: Space) -> None:
    # Archiving again keeps the first date.
    if space.archived_at is None:
        space.archived_at = utc_now()
        session.add(space)
        session.flush()


def restore_space(session: Session, space: Space) -> None:
    space.archived_at = None
    session.add(space)
    session.flush()
