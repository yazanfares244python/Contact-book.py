from datetime import datetime
import json
from pydantic import BaseModel, EmailStr, ValidationError, Field, PositiveInt
from pydantic_extra_types.phone_numbers import PhoneNumber
from time import sleep
# The class that represents the blueprint of a contact
class Contact(BaseModel):
    id: PositiveInt
    name: str = Field(min_length=1)
    category: str | None = None
    phone_num: PhoneNumber
    email: EmailStr
    address: str | None = None
    note: str | None = None
    favorite: bool = False
    creation_date: datetime
    modification_date: datetime | None = None
# The class that is responsible for the contact book's responsibilities such as adding, viewing, etc.
class ContactBook:
    # Initialized variable that will be used in this class
    def __init__(self):
        self.contacts = []
    # The function that adds a contact
    def add_contact(self, contact_function):
        name, phone_num, category, email, address, note = contact_function("Name", "name of the contact"), contact_function("Phone number", "phone number of the contact(starting with a +)"), contact_function("Category", "category of the contact(Optional)"), contact_function("Email", "email of the contact(Optional)"), contact_function("Address", "address of the contact"), contact_function("Note", "note for the contact")
        if any(contact_info["Name"] == name and contact_info["Phone number"] == phone_num and contact_info["Email"] == email):
            print("\nContact information already found.")
            return
        contact_info = {"ID": len(self.contacts)+1, "Name": name, "Category": category, "Email": email, "Phone number": phone_num, "Address": address, "Note": note, "Favorite": False, "Creation date": datetime.now(), "Modification date": None}
        try:
            Contact.model_validate(contact_info)
            self.contacts.append(contact_info)
            print(f"\nThe contact {name} has been added.")
        except ValidationError as e:
            print(f"\n{e}\n")
# The class that is responsible for the CLI commands which are mostly user inputs
class ContactBookCLI:
    pass
# The class that is responsible for the JSON data saving/parsing
class ContactBookJSON:
    pass