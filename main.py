from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from database import get_db, Base, engine
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel, Field
from typing import Literal, Any
from datetime import datetime, timezone
import service

app = FastAPI()
Base.metadata.create_all(bind=engine)



class BoardingSlotBase(BaseModel):
    slot_number: str = Field(..., max_length=50)
    room_size: Literal["SMALL", "MEDIUM", "LARGE"]
    price_per_day: float = Field(..., gt=0.0)  # Phải lớn hơn 0
    status: Literal["VACANT", "OCCUPIED"] = "VACANT"

class BoardingSlotCreate(BoardingSlotBase):
    pass

class BoardingSlotUpdate(BaseModel):
    slot_number: str | None = Field(None, max_length=50)
    room_size: Literal["SMALL", "MEDIUM", "LARGE"] | None = None
    price_per_day: float | None = Field(None, gt=0.0)
    status: Literal["VACANT", "OCCUPIED"] | None = None

class BoardingSlotResponse(BoardingSlotBase):
    id: int

    class Config:
        from_attributes = True


def make_response(status_code: int, message: str, data: Any = None, error: str = None, path: str = ""):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "error": error,
            "data": data,
            "path": path,
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        }
    )

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    error_phrase = "Bad Request"
    if exc.status_code == 404: error_phrase = "Not Found"
    elif exc.status_code == 500: error_phrase = "Internal Server Error"
        
    return make_response(
        status_code=exc.status_code,
        message=exc.detail,
        error=error_phrase,
        data=None,
        path=request.url.path
    )


@app.get("/health", tags=["Health"])
def get_health():
    return {"message": "app is running"}
    
@app.get("/connection", tags=["Connection"])
def get_connection(db: Session = Depends(get_db)):
    try:
        db.execute(text("select 1"))
        return {"message": "Kết nối thành công"}    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi kết nối database"
        )

@app.post("/boarding-slots", tags=["boarding-slots"])
def add_slot(request: Request, data: BoardingSlotCreate, db: Session = Depends(get_db)):
    new_slot_data = service.new_slot(db, data.model_dump())
    res_data = BoardingSlotResponse.model_validate(new_slot_data).model_dump()
    return make_response(
        status_code=210,  # hoặc 201 tuỳ ý bạn
        message="Thêm khoang lưu trú mới thành công",
        data=res_data,
        path=request.url.path
    )
    
@app.get("/boarding-slots", tags=["boarding-slots"])
def get_all_func(request: Request, db: Session = Depends(get_db)):
    result = service.get_all(db)
    res_data = [BoardingSlotResponse.model_validate(item).model_dump() for item in result]
    return make_response(
        status_code=200,
        message="Lấy danh sách thành công",
        data=res_data,
        path=request.url.path
    )
    
@app.get("/boarding-slots/{slot_id}", tags=["boarding-slots"])
def get_slot_by_id_func(slot_id: int, request: Request, db: Session = Depends(get_db)):
    result = service.get_slot_by_id(db, slot_id)
    res_data = BoardingSlotResponse.model_validate(result).model_dump()
    return make_response(
        status_code=200,
        message="Lấy chi tiết khoang lưu trú thành công",
        data=res_data,
        path=request.url.path
    )

@app.put("/boarding-slots/{slot_id}", tags=["boarding-slots"])
def update_slot_func(slot_id: int, request: Request, data: BoardingSlotUpdate, db: Session = Depends(get_db)):
    update_data = data.model_dump(exclude_unset=True)
    updated_slot = service.update_slot(db, slot_id, update_data)
    res_data = BoardingSlotResponse.model_validate(updated_slot).model_dump()
    return make_response(
        status_code=200,
        message="Cập nhật thông tin khoang lưu trú thành công",
        data=res_data,
        path=request.url.path
    )

@app.delete("/boarding-slots/{slot_id}", tags=["boarding-slots"])
def delete_slot_func(slot_id: int, request: Request, db: Session = Depends(get_db)):
    service.delete_slot(db, slot_id)
    return make_response(
        status_code=200,
        message="Xóa khoang lưu trú thành công",
        data=None,
        path=request.url.path
    )