from datetime import datetime
import json
from pydantic import BaseModel, EmailStr, ValidationError, Field, PositiveInt
from pydantic_extra_types.phone_numbers import PhoneNumber
from phonenumbers import parse, is_valid_number, NumberParseException
from email_validator import EmailNotValidError, validate_email
from time import sleep
# The class that represents the blueprint of a contact
class Contact(BaseModel):
    id: PositiveInt = Field(validation_alias="ID")
    name: str = Field(min_length=1, validation_alias="Name")
    category: str | None = Field(default=None, validation_alias="Category")
    phone_num: PhoneNumber = Field(validation_alias="Phone number")
    email: EmailStr | None = Field(default=None, validation_alias="Email")
    address: str | None = Field(default=None, validation_alias="Address")
    note: str | None = Field(default=None, validation_alias="Note")
    favorite: bool = Field(default=False, validation_alias="Favorite")
    creation_date: datetime = Field(validation_alias="Creation date")
    modification_date: datetime | None = Field(default=None, validation_alias="Modification date")
# The class that is responsible for the contact book's responsibilities such as adding, viewing, etc.
class ContactBook:
    # Initialized variable that will be used in this class
    def __init__(self):
        self.contacts = []
    # The function that adds a contact
    def add_contact(self, contact_function):
        name = contact_function("name of the contact", "name")
        phone_num = contact_function("phone number of the contact(starting with a +)", "phone number")
        category = contact_function("category of the contact(Optional)(Family, Work, etc.)", "category")
        email = contact_function("email of the contact(Optional)", "email")
        address = contact_function("address of the contact(Optional)", "address")
        note = contact_function("note for the contact(Optional)", "note")
        if any(contact_info["Phone number"] == phone_num and contact_info["Email"] == email for contact_info in self.contacts):
            print("\nContact information with the same phone number and email already found.")
            return
        contact_info = {"ID": len(self.contacts)+1, "Name": name, "Category": category, "Email": email, "Phone number": phone_num, "Address": address, "Note": note, "Favorite": False, "Creation date": datetime.now(), "Modification date": None}
        self.contacts.append(contact_info)
        print(f"\nThe contact {name} has been added.")
    # The function that displays the contacts
    def display_contacts(self, filter=None, key=None, value=None):
        if not self.contacts:
            print("\nNo data found.")
            return
        print("\nContacts: \n")
        for contact_info in self.contacts:
            if key is None or (filter == "search" and contact_info[key] == value) or (filter == "filter" and value in contact_info[key]) or (filter == "favorite" and contact_info[key] is value):
                print(f"{contact_info['ID']}) {contact_info['Name']} {self.convert_empty_value(contact_info, 'Category')}  {self.convert_empty_value(contact_info, 'Email')}  {contact_info['Phone number']} {self.convert_empty_value(contact_info, 'Address')} {self.convert_empty_value(contact_info, 'Note')} {'\u274c' if not contact_info['Favorite'] else '\u2b50'} {contact_info['Creation date']} {self.convert_empty_value(contact_info, 'Modification date')}")
    # The function that temporarily converts an empty value into N/A for displaying
    def convert_empty_value(self, contact_info: dict, key: str) -> str:
        if contact_info[key] in ("", None):
            return "N/A"
        return contact_info[key]
    # The function that deletes a contact
    def delete_contact(self, id_function, check_user_function):
        if not self.contacts:
            print("\nNo data found.")
            return
        self.display_contacts()
        contact_id = id_function(self.contacts)
        if check_user_function() == 'n':
            print("\nOk we will proceed as usual.")
            return
        for contact_info in self.contacts:
            if contact_info["ID"] == contact_id:
                self.contacts.remove(contact_info)
                print(f"\nThe contact with the contact ID {contact_id} has been deleted.")
                break
        self.reload_ids()
    # The function that reloads the ID's 
    def reload_ids(self):
        for id, contact_info in enumerate(self.contacts, start=1):
            contact_info["ID"] = id
    # The function that clears the entire contact book
    def clear_contacts(self, check_user_function):
        if not self.contacts:
            print("\nNo data found.")
            return
        if check_user_function() == 'y':
            self.contacts.clear()
            print("\nThe contact book has been cleared.")
            return
        print("\nOk we will proceed as usual.")
    # The function that edits a contacts attribute
    def edit_contact_attribute(self, id_function, attribute_function, contact_function):
        if not self.contacts:
            print("\nNo data found.")
            return
        attribute = attribute_function()
        self.display_contacts()
        contact_id = id_function(self.contacts)
        for contact_info in self.contacts:
            if contact_info["ID"] == contact_id:
                initial_value, final_value = contact_info[attribute], contact_function(f"new version of the {attribute.lower()} for the contact with the contact ID {contact_id}", attribute.lower())
                if initial_value == final_value:
                    print(f"\nThe {attribute.lower()} is already the same.")
                    break
                contact_info[attribute], contact_info["Modification date"] = final_value, datetime.now()
                print(f"\nThe {attribute.lower()} of the contact with the contact ID {contact_id} has been edited.")
                break
    # The function that searches for a contact using the name
    def search_contact(self, contact_function):
        if not self.contacts:
            print('\nNo data found.')
            return
        contact_name = contact_function("name of the contact to search it", "name")
        if all(contact_info["Name"] != contact_name for contact_info in self.contacts):
            print("\nNo such contact found.")
            return
        self.display_contacts("search", "Name", contact_name)
    # The function that filters the contacts
    def filter_contacts(self, contact_function, attribute_function):
        if not self.contacts:
            print("\nNo data found.")
            return
        attribute = attribute_function()
        if attribute in ("Phone number", "Email"):
            print("\nUnfilterable attribute.")
            return
        contact_attribute = contact_function(f"{attribute.lower()} to filter the contacts", attribute.lower())
        if all(contact_attribute not in contact_info[attribute] for contact_info in self.contacts):
            print("\nNo filtered data found.")
            return
        self.display_contacts("filter", attribute, contact_attribute)
    # The function that sorts the contacts alphabetically
    def sort_contacts(self):
        if not self.contacts:
            print("\nNo data found.")
            return
        self.contacts = sorted(self.contacts, key=lambda contact_info: contact_info["Name"])
        self.reload_ids()
        print("\nThe contacts has been alphaetically sorted.")
    # The function that handles the favorite contacts responsibilities such as adding, removing and viewing
    def favorite_function(self, id_function, operation: str):
        if not self.contacts:
            print("\nNo data found.")
            return
        if operation == 'add':
            self.display_contacts()
            contact_id = id_function(self.contacts)
            for contact_info in self.contacts:
                if contact_id == contact_info["ID"]:
                    if contact_info['Favorite']:
                        print("\nThe contact is already a favorite.")
                        break
                    contact_info["Favorite"] = True
                    print(f"\nThe contact has been added into the favorites list")
                    break
        if not [contact_info for contact_info in self.contacts if contact_info["Favorite"]]:
            print("\nNo favorite contacts found.")
            return
        if operation == 'view':
            self.display_contacts("favorite", "Favorite", True)
            return
        if operation == 'remove':
            self.display_contacts()
            contact_id = id_function(self.contacts)
            for contact_info in self.contacts:
                if contact_id == contact_info["ID"]:
                    if not contact_info['Favorite']:
                        print("\nThe contact is already not a favorite.")
                        break
                    contact_info["Favorite"] = False
                    print("\nThe contact has been removed from the favorites list.")
                    break
    # The function that displays the statistics
    def display_stats(self):
        if not self.contacts:
            print("\nNo data found.")
            return
        print(f"""
Number of contacts found -> {len(self.contacts)}
Number of favorite contacts found -> {len([contact_info for contact_info in self.contacts if contact_info['Favorite']])}
Number of modified contacts found -> {len([contact_info for contact_info in self.contacts if contact_info['Modification date'] is not None])}""")
# The class that is responsible for the CLI commands which are mostly user inputs
class ContactBookCLI:
    # Initialized attributes that will be used in this class
    def __init__(self):
        self.contact_book = ContactBook()
        self.contact_data = ContactBookJSON()
    # The function that validates the input
    def validate_input(self, user_input: str, text: str) -> bool:
        conditions = {
            "EmailIsValid": "email" in text and (not user_input or validate_email(user_input)),
            "PhoneNumberIsValid": "phone number" in text and is_valid_number(parse(user_input)),
            "NameIsNotEmpty": "name" in text and user_input,
            "InputIsOptional": any(optional_input in text for optional_input in ["category", "address", "note"])
        }
        if any(conditions[condition] for condition in conditions.keys()):
            return True
        return False
    # The function that asks the user for an input
    def user_input(self, text: str, parameter: str) -> str:
        while True:
            try:
                user_input = input(f"Enter the {text} ->: ").strip()
                if self.validate_input(user_input, text):
                    return user_input if parameter not in ("name", "category") else user_input.capitalize()
                print("Enter a valid input.")   
            except (NumberParseException, EmailNotValidError) as e:
                print(f"{e}")
    # The function that asks the user for an ID input
    def id_input(self, contact_list: list) -> int:
        while True:
            try:
                contact_id = int(input("Enter the ID ->: "))
                if 0 < contact_id <= len(contact_list):
                    return contact_id
                print("Enter a valid ID.")
            except ValueError:
                print("Invalid ID, pick again.")
    # The function that makes the user sure about their decision
    def check_user_input(self) -> str:
        while True:
            is_sure = input("Are you sure?(y/n) ->: ").lower().strip()
            if is_sure in ("y", "n"):
                return is_sure
            print("Enter a valid input.(Options: y/n)")
    # The function that asks for an attribute
    def attribute_input(self) -> str:
        while True:
            attribute = input('Enter the attribute(Name, Phone number, Email, Address, Note, Category) ->: ').capitalize().strip()
            if attribute in ("Name", "Phone number", "Email", "Address", "Note", "Category"):
                return attribute
            print("Enter a valid option.(Options: Name, Phone number, Email, Address, Note, Category)")
    # The function that displays the options
    def display_options(self):
        print("""\n1. Add a contact\n2. View contacts\n3. Delete a contact\n4. Clear contacts\n5. Edit a contact\n6. Search for a contact by name\n7. Filter contacts\n8. Sort contacts alphabetically\n9. Add a contact into the favorites list\n10. Remove a contact from the favorites list\n11. View favorite contacts\n12. View contact statistics\n13. Exit""")
    # The function that runs the program
    def run_program(self):
        print("--- CONTACT BOOK ---")
        self.contact_book.contacts = self.contact_data.read_file()
        while True:
            self.display_options()
            option = input('Enter your option(1-13) ->: ').strip()
            if option == '1':
                self.contact_book.add_contact(self.user_input)
            elif option == '2':
                self.contact_book.display_contacts()
            elif option == '3':
                self.contact_book.delete_contact(self.id_input, self.check_user_input)
            elif option == '4':
                self.contact_book.clear_contacts(self.check_user_input)
            elif option == '5':
                self.contact_book.edit_contact_attribute(self.id_input, self.attribute_input, self.user_input)
            elif option == '6':
                self.contact_book.search_contact(self.user_input)
            elif option == '7':
                self.contact_book.filter_contacts(self.user_input, self.attribute_input)
            elif option == '8':
                self.contact_book.sort_contacts()
            elif option == '9':
                self.contact_book.favorite_function(self.id_input, "add")
            elif option == '10':
                self.contact_book.favorite_function(self.id_input, "remove")
            elif option == '11':
                self.contact_book.favorite_function(None, "view")
            elif option == '12':
                self.contact_book.display_stats()
            elif option == '13':
                print("Ok wait a moment...")
                sleep(1.5)
                print("Saving data...")
                self.contact_data.write_file(self.contact_book.contacts)
                sleep(2)
                print("Exiting...")
                sleep(1.5)
                break
            else:
                print("\nInvalid option.")
# The class that is responsible for the JSON data saving/parsing
class ContactBookJSON:
    # The function that reads the data from the file and loads it into the program
    def read_file(self):
        try:
            with open("contacts.json", encoding="utf-8") as f:
                contact_data = json.load(f)
                if type(contact_data) is not list:
                    return []
                for contact_info in contact_data:
                    Contact.model_validate(contact_info)
                return contact_data        
        except FileNotFoundError:
            return []
        except (OSError, ValidationError) as e:
            print(f"\n{e}\n")
        except json.JSONDecodeError as e:
            print(f"\n{e}\nIt seems that the file has corrupted JSON data, this could occur if the creator of this program has updated the structure of the JSON parsing.\nTherefore the expenses will be reset.\nWe thank you for your understanding.\n")
            return []
    # The function that retireves the data from the program and write it into the file
    def write_file(self, contact_list: list):
        try:
            with open("contacts.json", "w", encoding="utf-8") as f:
                json.dump(contact_list, f, ensure_ascii=False, sort_keys=True, indent=4, default=datetime.isoformat)
        except OSError as e:
            print(f"\n{e}\n")
ContactBookCLI().run_program()
