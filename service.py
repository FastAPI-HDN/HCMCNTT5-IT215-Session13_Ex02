from models import BoardingSlot
from sqlalchemy.orm import Session
from fastapi import HTTPException

def new_slot(db: Session, data: dict):
    check_exist = db.query(BoardingSlot).filter(BoardingSlot.slot_number == data["slot_number"]).first()
    if check_exist:
        raise HTTPException(
            status_code=400,
            detail="Slot number already exists"
        )
    try:
        new_document = BoardingSlot(**data)
        db.add(new_document)
        db.commit()
        db.refresh(new_document)
        return new_document
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Thêm khoang lưu trú thất bại"
        )
        
def get_all(db: Session):
    try:
        return db.query(BoardingSlot).all()
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Thất bại: {e}"
        )
        
def get_slot_by_id(db: Session, id: int):
    slot = db.query(BoardingSlot).filter(BoardingSlot.id == id).first()
    if not slot:
        raise HTTPException(
            status_code=404,
            detail="Boarding slot not found"
        )
    return slot

def update_slot(db: Session, id: int, data: dict):
    slot = db.query(BoardingSlot).filter(BoardingSlot.id == id).first()
    if not slot:
        raise HTTPException(
            status_code=404,
            detail="Boarding slot not found"
        )
        
    if "slot_number" in data and data["slot_number"] != slot.slot_number:
        check_code = db.query(BoardingSlot).filter(BoardingSlot.slot_number == data["slot_number"]).first()
        if check_code:
            raise HTTPException(
                status_code=400,
                detail="Slot number already exists"
            )
            
    try:
        # Ghi đè thuộc tính bằng model_dump(exclude_unset=True) chuyển từ controller xuống
        for key, value in data.items():
            setattr(slot, key, value)
            
        db.commit()
        db.refresh(slot)
        return slot
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Cập nhật thất bại"
        )

def delete_slot(db: Session, id: int):
    slot = db.query(BoardingSlot).filter(BoardingSlot.id == id).first()
    if not slot:
        raise HTTPException(
            status_code=404,
            detail="Boarding slot not found"
        )
    try:
        db.delete(slot)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Xóa thất bại"
        )