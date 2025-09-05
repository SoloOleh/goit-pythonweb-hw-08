from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import ContactCreate, ContactUpdate, ContactOut
from app.crud import (
    list_contacts,
    get_contact,
    create_contact,
    update_contact,
    delete_contact,
    upcoming_birthdays,
)
from app.deps import get_db

router = APIRouter()


@router.post("/", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact_endpoint(payload: ContactCreate, db: Session = Depends(get_db)):
    try:
        contact = create_contact(db, payload)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="email must be unique"
        )
    return contact


@router.get("/", response_model=List[ContactOut])
def list_contacts_endpoint(
    q: Optional[str] = Query(
        None, description="Search in first_name, last_name, email"
    ),
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return list_contacts(
        db, q=q, first_name=first_name, last_name=last_name, email=email
    )


@router.get("/birthdays/upcoming", response_model=List[ContactOut])
def upcoming_birthdays_endpoint(
    days: int = Query(7, ge=1, le=365, description="How many days ahead to look"),
    db: Session = Depends(get_db),
):
    return upcoming_birthdays(db, days=days)


@router.get("/{contact_id}", response_model=ContactOut)
def get_contact_endpoint(contact_id: int, db: Session = Depends(get_db)):
    contact = get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    return contact


@router.put("/{contact_id}", response_model=ContactOut)
def update_contact_endpoint(
    contact_id: int, payload: ContactUpdate, db: Session = Depends(get_db)
):
    contact = get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    try:
        contact = update_contact(db, contact, payload)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="email must be unique"
        )
    return contact


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact_endpoint(contact_id: int, db: Session = Depends(get_db)):
    contact = get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    delete_contact(db, contact)
    return None
