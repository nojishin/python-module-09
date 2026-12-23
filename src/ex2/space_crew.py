from datetime import UTC, datetime
from enum import Enum
from typing import Self

from pydantic import BaseModel, Field, ValidationError, model_validator

LONG_MISSION_DAYS = 365
EXPERIENCED_YEARS = 5
MIN_EXPERIENCED_RATIO = 0.5


class Rank(Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(ge=1, le=3650)
    crew: list[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def check_mission_rules(self) -> Self:
        if not self.mission_id.startswith("M"):
            msg = 'Mission ID must start with "M"'
            raise ValueError(msg)

        if not any(
            member.rank in (Rank.COMMANDER, Rank.CAPTAIN)
            for member in self.crew
        ):
            msg = "Mission must have at least one Commander or Captain"
            raise ValueError(msg)

        if self.duration_days > LONG_MISSION_DAYS:
            experienced = sum(
                member.years_experience >= EXPERIENCED_YEARS
                for member in self.crew
            )
            if experienced / len(self.crew) < MIN_EXPERIENCED_RATIO:
                msg = (
                    f"Long missions (> {LONG_MISSION_DAYS} days) need "
                    f"{MIN_EXPERIENCED_RATIO:.0%} experienced crew "
                    f"({EXPERIENCED_YEARS}+ years)"
                )
                raise ValueError(msg)

        if not all(member.is_active for member in self.crew):
            msg = "All crew members must be active"
            raise ValueError(msg)

        return self


def print_stats(mission: SpaceMission) -> None:
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions:.1f}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    print(
        "\n".join(
            f"- {crew.name} ({crew.rank.value}) - {crew.specialization}"
            for crew in mission.crew
        ),
    )


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 40)
    print("Valid mission created:")

    mission = SpaceMission(
        mission_id="M2024_MARS",
        mission_name="Mars Colony Establishment",
        launch_date=datetime.now(UTC),
        destination="Mars",
        duration_days=900,
        budget_millions=2500.0,
        crew=[
            CrewMember(
                member_id="CM001",
                name="Sarah Connor",
                rank=Rank.COMMANDER,
                age=45,
                specialization="Mission Command",
                years_experience=20,
            ),
            CrewMember(
                member_id="CM002",
                name="John Smith",
                rank=Rank.LIEUTENANT,
                age=35,
                specialization="Navigation",
                years_experience=10,
            ),
            CrewMember(
                member_id="CM003",
                name="Alice Johnson",
                rank=Rank.OFFICER,
                age=29,
                specialization="Engineering",
                years_experience=4,
            ),
        ],
    )
    print_stats(mission)
    print()

    print("=" * 40)
    print("Expected validation error:")
    try:
        SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            launch_date=datetime.now(UTC),
            destination="Mars",
            duration_days=900,
            budget_millions=2500.0,
            crew=[
                CrewMember(
                    member_id="CM001",
                    name="Sarah Connor",
                    rank=Rank.CADET,  # invalid: no Commander or Captain
                    age=45,
                    specialization="Communications",
                    years_experience=20,
                ),
                CrewMember(
                    member_id="CM002",
                    name="John Smith",
                    rank=Rank.LIEUTENANT,
                    age=35,
                    specialization="Navigation",
                    years_experience=10,
                ),
                CrewMember(
                    member_id="CM003",
                    name="Alice Johnson",
                    rank=Rank.OFFICER,
                    age=29,
                    specialization="Engineering",
                    years_experience=4,
                ),
            ],
        )
    except ValidationError as e:
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))


if __name__ == "__main__":
    main()
