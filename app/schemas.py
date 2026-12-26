from pydantic import BaseModel, Field


class Measurement(BaseModel):
    device_id: str = Field(min_length=1, max_length=100)
    parameter: str = Field(min_length=1, max_length=100)
    value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=30)


class MeasurementLimit(BaseModel):
    parameter: str = Field(min_length=1, max_length=100)
    unit: str = Field(min_length=1, max_length=30)
    min_value: float = Field(allow_inf_nan=False)
    max_value: float = Field(allow_inf_nan=False)


class MeasurementResponse(BaseModel):
    id: int
    device_id: str
    parameter: str
    value: float
    unit: str
    status: str