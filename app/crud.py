from datetime import date
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError

from app.models import Contact
from app.schemas import ContactCreate, ContactUpdate


def list_contacts(
    db: Session,
    q: Optional[str] = None,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
) -> list[Contact]:
    stmt = select(Contact)
    filters = []
    if q:
        like = f"%{q.strip()}%"
        filters.append(
            or_(
                Contact.first_name.ilike(like),
                Contact.last_name.ilike(like),
                Contact.email.ilike(like),
            )
        )
    if first_name:
        filters.append(Contact.first_name.ilike(f"%{first_name.strip()}%"))
    if last_name:
        filters.append(Contact.last_name.ilike(f"%{last_name.strip()}%"))
    if email:
        filters.append(Contact.email.ilike(f"%{email.strip()}%"))

    if filters:
        stmt = stmt.where(*filters)

    stmt = stmt.order_by(Contact.id.asc())
    return list(db.scalars(stmt))


def get_contact(db: Session, contact_id: int) -> Contact | None:
    return db.get(Contact, contact_id)


def create_contact(db: Session, data: ContactCreate) -> Contact:
    contact = Contact(**data.model_dump())
    db.add(contact)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(contact)
    return contact


def update_contact(db: Session, contact: Contact, data: ContactUpdate) -> Contact:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(contact, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(contact)
    return contact


def delete_contact(db: Session, contact: Contact) -> None:
    db.delete(contact)
    db.commit()


def upcoming_birthdays(db: Session, days: int = 7) -> list[Contact]:
    today = date.today()
    contacts = list(db.scalars(select(Contact)))
    result: list[Contact] = []
    for c in contacts:
        if c.birthday is None:
            continue
        try:
            next_bday = date(today.year, c.birthday.month, c.birthday.day)
        except ValueError:
            if c.birthday.month == 2 and c.birthday.day == 29:
                next_bday = date(today.year, 2, 28)
            else:
                continue
        if next_bday < today:
            try:
                next_bday = date(today.year + 1, c.birthday.month, c.birthday.day)
            except ValueError:
                if c.birthday.month == 2 and c.birthday.day == 29:
                    next_bday = date(today.year + 1, 2, 28)
                else:
                    continue
        delta = (next_bday - today).days
        if 0 <= delta <= days:
            result.append(c)
    return result
