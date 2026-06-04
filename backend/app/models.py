"""Pydantic models shared by the API and storage layers."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field, computed_field


def _now() -> datetime:
    return datetime.now(timezone.utc)


# Default safe range per sensor type. A reading outside [low, high] is an alert.
THRESHOLDS: dict[str, tuple[float, float]] = {
    "temperature": (5.0, 35.0),     # degrees Celsius
    "humidity": (20.0, 80.0),       # percent
    "soil_moisture": (30.0, 90.0),  # percent
}


class ReadingIn(BaseModel):
    """A reading as posted by a device."""

    device_id: str = Field(..., examples=["greenhouse-1"])
    sensor: str = Field(..., examples=["temperature"])
    value: float = Field(..., examples=[22.5])
    unit: str = Field(default="", examples=["C"])


class Reading(ReadingIn):
    """A stored reading, with database id, timestamp and alert flag."""

    id: int
    recorded_at: datetime = Field(default_factory=_now)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def alert(self) -> bool:
        """True when the value falls outside the safe range for its sensor."""
        low, high = THRESHOLDS.get(self.sensor, (float("-inf"), float("inf")))
        return self.value < low or self.value > high

    def to_payload(self) -> dict:
        """JSON-friendly dict (includes the computed alert flag)."""
        return self.model_dump(mode="json")


class SensorStat(BaseModel):
    """Aggregated stats for a single sensor type."""

    sensor: str
    count: int
    latest: float | None = None
    minimum: float | None = None
    maximum: float | None = None
    average: float | None = None
    alerts: int = 0
