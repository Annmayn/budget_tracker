from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BeforeValidator

from app.auth.dependencies import CurrentUser
from app.db import SessionDep
from app.spaces.dependencies import CurrentSpace
from app.transactions import service
from app.transactions.schemas import (
    DatabaseId,
    TransactionCreate,
    TransactionRead,
    TransactionUpdate,
)


def parse_month(value: str) -> date:
    return date.fromisoformat(f"{value}-01")


# Sent as YYYY-MM, and read as the first day of that month.
Month = Annotated[date, BeforeValidator(parse_month), Query(description="YYYY-MM")]

router = APIRouter(prefix="/spaces/{space_id}/transactions")


@router.get("")
def get_transactions(
    month: Month, space: CurrentSpace, session: SessionDep
) -> list[TransactionRead]:
    return [
        TransactionRead.model_validate(transaction, from_attributes=True)
        for transaction in service.list_transactions(session, space.id, month)
    ]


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


@router.put("/{transaction_id}")
def update_transaction(
    transaction_id: DatabaseId,
    data: TransactionUpdate,
    space: CurrentSpace,
    session: SessionDep,
) -> TransactionRead:
    transaction = service.update_transaction(session, space.id, transaction_id, data)
    session.commit()
    return TransactionRead.model_validate(transaction, from_attributes=True)


@router.delete("/{transaction_id}", status_code=204)
def delete_transaction(
    transaction_id: DatabaseId, space: CurrentSpace, session: SessionDep
) -> None:
    service.delete_transaction(session, space.id, transaction_id)
    session.commit()
