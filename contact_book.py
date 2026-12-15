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
        name, phone_num, category, email, address, note = contact_function("Name", "name of the contact"), contact_function("Phone number", "phone number of the contact(starting with a +)"), contact_function("Category", "category of the contact(Optional)"), contact_function("Email", "email of the contact(Optional)"), contact_function("Address", "address of the contact(Optional)"), contact_function("Note", "note for the contact(Optional)")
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
    # Initialized attributes that will be used in this class
    def __init__(self):
        self.contact_book = ContactBook()
        self.contact_data = ContactBookJSON()
    # The function that asks the user for an input
    def user_input(self, parameter: str, text: str):
        user_input = input(f"Enter the {text} ->: ").strip()
        if "Optional" not in text:
            return user_input if parameter != "Name" else user_input.capitalize()
        if user_input:
            return user_input
        return None
    # The function that displays the options
    def display_options(self):
        print("""\n1. Add a contact\n2. View contacts\n3. Delete a contact\n4. Clear contacts\n5. Edit a contact\n6. Search for a contact by name\n7. Filter contacts\n8. Sort contacts alphabetically\n9. Add a contact into the favorites list\n10. Remove a contact from the favorites list\n11. View favorite contacts\n12. View contact statistics\n13. Exit""")
    # The function that runs the program
    def run_program(self):
        print("--- CONTACT BOOK ---")
        self.contact_book.contacts = []
        while True:
            self.display_options()
            option = input('Enter your option(1-13) ->: ').strip()
            if option == '1':
                self.contact_book.add_contact(self.user_input)
# The class that is responsible for the JSON data saving/parsing
class ContactBookJSON:
    pass