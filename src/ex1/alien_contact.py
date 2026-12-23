from datetime import UTC, datetime
from enum import Enum
from typing import Self

from pydantic import BaseModel, Field, ValidationError, model_validator

MIN_TELEPATHIC_WITNESSES = 3
STRONG_SIGNAL_THRESHOLD = 7.0


class ContactType(Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(ge=0.0, le=10.0)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: str | None = Field(default=None, max_length=500)
    is_verified: bool = False

    @model_validator(mode="after")
    def check_contact_rules(self) -> Self:
        if not self.contact_id.startswith("AC"):
            msg = 'Contact ID must start with "AC"'
            raise ValueError(msg)
        if self.contact_type == ContactType.PHYSICAL and not self.is_verified:
            msg = "Physical contact reports must be verified"
            raise ValueError(msg)
        if (
            self.contact_type == ContactType.TELEPATHIC
            and self.witness_count < MIN_TELEPATHIC_WITNESSES
        ):
            msg = (
                "Telepathic contact requires at least "
                f"{MIN_TELEPATHIC_WITNESSES} witnesses"
            )
            raise ValueError(msg)
        if (
            self.signal_strength > STRONG_SIGNAL_THRESHOLD
            and not self.message_received
        ):
            msg = (
                f"Strong signals (> {STRONG_SIGNAL_THRESHOLD}) "
                "should include received messages"
            )
            raise ValueError(msg)

        return self


def print_stats(contact: AlienContact) -> None:
    print(f"ID: {contact.contact_id}")
    print(f"Type: {contact.contact_type.value}")
    print(f"Location: {contact.location}")
    print(f"Signal: {contact.signal_strength}/10")
    print(f"Duration: {contact.duration_minutes} minutes")
    print(f"Witnesses: {contact.witness_count}")
    if contact.message_received:
        print(f"Message: '{contact.message_received}'")


def main() -> None:
    print("Alien Contact Log Validation")
    print("=" * 40)
    print("Valid contact report:")
    contact = AlienContact(
        contact_id="AC_2024_001",
        timestamp=datetime.now(UTC),
        contact_type=ContactType.RADIO,
        location="Area 51, Nevada",
        signal_strength=8.5,
        duration_minutes=45,
        witness_count=5,
        message_received="Greetings from Zeta Reticuli",
    )
    print_stats(contact)
    print()

    print("=" * 40)
    print("Expected validation error:")
    try:
        AlienContact(
            contact_id="AC_2024_001",
            timestamp=datetime.now(UTC),
            contact_type=ContactType.TELEPATHIC,
            location="Area 51, Nevada",
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=2,  # invalid: telepathic needs 3+
            message_received="Greetings from Zeta Reticuli",
        )
    except ValidationError as e:
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))


if __name__ == "__main__":
    main()
