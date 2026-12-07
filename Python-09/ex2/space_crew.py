#!usr/bin/env python3

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, ValidationError, model_validator


class Rank(str, Enum):
    cadet = "cadet"
    officer = "officer"
    lieutenant = "lieutenant"
    captain = "captain"
    commander = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(..., min_length=5, max_length=15)
    mission_name: str = Field(..., min_length=3, max_length=100)
    destination: str = Field(..., min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(..., ge=1, le=3650)
    crew: list[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(..., ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def validate_mission_rules(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")
        has_leader = any(
            m.rank in (Rank.commander, Rank.captain) for m in self.crew
        )
        if not has_leader:
            raise ValueError(
                "Mission must have at least one Commander or Captain"
            )
        if self.duration_days > 365:
            experienced = sum(1 for m in self.crew if m.years_experience >= 5)
            if experienced < len(self.crew) / 2:
                raise ValueError(
                    "Long missions (> 35 days) need 50% experienced crew "
                    "(5+ years)"
                )
        if not all(m.is_active for m in self.crew):
            raise ValueError("All crew members must be active")
        return self


def print_mission(mission: SpaceMission) -> None:
    print("Valid mission created:")
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    for member in mission.crew:
        rank_label = member.rank.value
        print(f"- {member.name} ({rank_label}) - {member.specialization}")


def build_sample_crew() -> list[CrewMember]:
    return [
        CrewMember(
            member_id="CM001", name="Sarah Connor", rank=Rank.commander,
            age=42, specialization="Mission Command", years_experience=15,
        ),
        CrewMember(
            member_id="CM002", name="John Smith", rank=Rank.lieutenant,
            age=34, specialization="Navigation", years_experience=7,
        ),
        CrewMember(
            member_id="CM003", name="Alice Johnson", rank=Rank.officer,
            age=29, specialization="Engineering", years_experience=3,
        ),
    ]


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 41)
    try:
        mission = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime(2027, 5, 10, 8, 0),
            duration_days=900,
            crew=build_sample_crew(),
            budget_millions=2500.0,
        )
        print_mission(mission)
    except ValidationError as e:
        for err in e.errors():
            print(err["msg"].removeprefix("Value Error, "))

    print("=" * 41)
    try:
        crew_no_leader = [build_sample_crew()[2]]
        SpaceMission(
            mission_id="M2024_EUROPA", mission_name="Europa Probe",
            destination="Europa", launch_date=datetime(2028, 1, 15, 12, 0),
            duration_days=400, crew=crew_no_leader, budget_millions=1200.0,
        )
    except ValidationError as e:
        print("Expected validation error:")
        for err in e.errors():
            print(err["msg"].removepprefix("Value error, "))


if __name__ == "__main__":
    main()
