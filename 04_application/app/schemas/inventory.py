
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StockOperationCreate(BaseModel):
    product_id: int = Field(gt=0)
    transaction_type: Literal["receive", "issue", "transfer"]
    quantity: int = Field(gt=0)

    source_location_id: int | None = Field(default=None, gt=0)
    destination_location_id: int | None = Field(default=None, gt=0)

    reference: str | None = Field(default=None, max_length=100)
    note: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_locations(self):
        if self.transaction_type == "receive":
            if self.destination_location_id is None:
                raise ValueError("برای ورود کالا باید مقصد مشخص شود")
            if self.source_location_id is not None:
                raise ValueError("ورود کالا نباید مبدأ داشته باشد")

        elif self.transaction_type == "issue":
            if self.source_location_id is None:
                raise ValueError("برای خروج کالا باید مبدأ مشخص شود")
            if self.destination_location_id is not None:
                raise ValueError("خروج کالا نباید مقصد داشته باشد")

        elif self.transaction_type == "transfer":
            if self.source_location_id is None or self.destination_location_id is None:
                raise ValueError("برای انتقال، مبدأ و مقصد الزامی هستند")
            if self.source_location_id == self.destination_location_id:
                raise ValueError("مبدأ و مقصد انتقال باید متفاوت باشند")

        return self


class StockTransactionResponse(BaseModel):
    id: int
    product_id: int
    transaction_type: str
    quantity: int
    source_location_id: int | None
    destination_location_id: int | None
    reference: str | None
    note: str | None

    model_config = ConfigDict(from_attributes=True)


class InventoryItemResponse(BaseModel):
    id: int
    product_id: int
    location_id: int
    quantity: int

    model_config = ConfigDict(from_attributes=True)
