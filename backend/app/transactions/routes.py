from fastapi import APIRouter

from app.auth.dependencies import CurrentUser
from app.db import SessionDep
from app.spaces.dependencies import CurrentSpace
from app.transactions import service
from app.transactions.schemas import TransactionCreate, TransactionRead

router = APIRouter(prefix="/spaces/{space_id}/transactions")


@router.post("", status_code=201)
def create_transaction(
    data: TransactionCreate,
    space: CurrentSpace,
    user: CurrentUser,
    session: SessionDep,
) -> TransactionRead:
    transaction = service.create_transaction(session, space, user.id, data)
    session.commit()
    return TransactionRead.model_validate(transaction, from_attributes=True)
