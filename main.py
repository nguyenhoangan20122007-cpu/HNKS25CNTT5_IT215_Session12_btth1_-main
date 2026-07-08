from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import ParkingSlotCreate, ParkingSlotModel
from UserService import UserService

Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_timestamp():
    return datetime.now(timezone.utc).isoformat()

def response(status_code: int, message: str, error, data, path: str):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": get_timestamp()
    }

def parking_slot_data(slot: ParkingSlotModel):
    return {
        "id": slot.id,
        "slot_code": slot.slot_code,
        "zone_name": slot.zone_name,
        "max_weight": slot.max_weight,
        "is_available": slot.is_available
    }

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    error_name = {
        400: "Bad Request",
        404: "Not Found"
    }.get(exc.status_code, "Error")

    return JSONResponse(
        status_code=exc.status_code,
        content=response(
            exc.status_code,
            exc.detail,
            error_name,
            None,
            request.url.path
        )
    )

@app.post("/parking-slots", status_code=status.HTTP_201_CREATED)
def create_parking_slot(slot: ParkingSlotCreate, request: Request, db: Session = Depends(get_db)):
    new_slot = UserService.create_parking_slot(db, slot)

    return response(
        status.HTTP_201_CREATED,
        "Thêm vị trí đỗ xe thành công",
        None,
        parking_slot_data(new_slot),
        request.url.path
    )

@app.get("/parking-slots", status_code=status.HTTP_200_OK)
def get_parking_slots(request: Request, db: Session = Depends(get_db)):
    slots = UserService.get_all_parking_slots(db)

    return response(
        status.HTTP_200_OK,
        "Lấy danh sách thành công",
        None,
        [parking_slot_data(slot) for slot in slots],
        request.url.path
    )

@app.get("/parking-slots/{slot_id}", status_code=status.HTTP_200_OK)
def get_parking_slot_detail(slot_id: int, request: Request, db: Session = Depends(get_db)):
    slot = UserService.get_parking_slot_by_id(db, slot_id)

    return response(
        status.HTTP_200_OK,
        "Lấy chi tiết thành công",
        None,
        parking_slot_data(slot),
        request.url.path
    )
