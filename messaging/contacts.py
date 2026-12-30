import json

from pathlib import Path

from messaging.models import Contact


CONTACTS_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "contacts.json"
)


def load_contacts():

    if not CONTACTS_FILE.exists():

        return []

    with open(
        CONTACTS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def save_contacts(contacts):

    CONTACTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        CONTACTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            contacts,
            file,
            indent=4,
            ensure_ascii=False
        )


def add_contact(name, phone):

    name = name.strip()

    phone = phone.replace(" ", "").replace("-", "")

    # Convert Indian 10-digit number
    # to international format.

    if phone.isdigit() and len(phone) == 10:

        phone = "+91" + phone

    contact = Contact(
        name=name,
        phone=phone
    )

    contacts = load_contacts()

    for existing in contacts:

        if existing["phone"] == phone:

            raise ValueError(
                "Phone number already exists."
            )

    contacts.append(
        contact.model_dump()
    )

    save_contacts(contacts)

    return contact.model_dump()


def search_contacts(name):

    name = name.lower().strip()

    if not name:

        return []

    contacts = load_contacts()

    exact_matches = [
        contact
        for contact in contacts
        if contact["name"].lower() == name
    ]

    if exact_matches:

        return exact_matches

    return [
        contact
        for contact in contacts
        if name in contact["name"].lower()
    ]


def delete_contact(phone):

    contacts = load_contacts()

    updated = [
        contact
        for contact in contacts
        if contact["phone"] != phone
    ]

    save_contacts(updated)

    return len(updated) < len(contacts)