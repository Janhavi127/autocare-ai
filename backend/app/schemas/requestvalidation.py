
import re
from pydantic import BaseModel, Field, field_validator


class PhoneValidation(BaseModel):
    phone: str = Field(
        ...,
        min_length=10,
        max_length=15,
        description="Customer phone number"
    )

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        value = value.strip()

        if not re.fullmatch(r"\+?[0-9]{10,15}", value):
            raise ValueError(
                "Phone number must contain 10-15 digits "
                "and may start with +"
            )

        return value


class RegistrationValidation(BaseModel):
    registration_number: str = Field(
        ...,
        min_length=5,
        max_length=20
    )

    @field_validator("registration_number")
    @classmethod
    def validate_registration(cls, value):
        value = value.strip().upper()

        if not re.fullmatch(r"[A-Z0-9 -]{5,20}", value):
            raise ValueError("Invalid vehicle registration number")

        return value


class NameValidation(BaseModel):
    name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty")

        return value


class IssueDescriptionValidation(BaseModel):
    issue_description: str = Field(
        ...,
        min_length=5,
        max_length=1000
    )

    @field_validator("issue_description")
    @classmethod
    def validate_issue(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Issue description cannot be empty")

        return value
