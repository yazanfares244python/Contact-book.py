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
    pass
# The class that is responsible for the CLI commands which are mostly user inputs
class ContactBookCLI:
    pass
# The class that is responsible for the JSON data saving/parsing
class ContactBookJSON:
    pass