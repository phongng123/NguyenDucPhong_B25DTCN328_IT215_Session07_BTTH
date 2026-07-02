from fastapi import FastAPI, status, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse

app = FastAPI()

# Dữ liệu nội bộ trong bộ nhớ tạm
promo_codes_db = {
    "SUMMER25": {"code": "SUMMER25", "discount_rate": 0.15, "max_budget": 50000000, "is_active": True},
    "WELCOME50": {"code": "WELCOME50", "discount_rate": 0.50, "max_budget": 10000000, "is_active": False}
}

# Model nội bộ chứa cả trường ngân sách chiến dịch nhạy cảm (Cấm lộ)
class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int # Trường nhạy cảm - Không được lộ ra Client!
    is_active: bool

class PromoPublic(BaseModel):
    code: str
    discount_rate: float


@app.get("/promos/{code}", response_model=PromoPublic)
def get_promo(code: str):
    if code not in promo_codes_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Mã giảm giá không tồn tại"
        )
        
    promo = promo_codes_db[code]
    
    if not promo["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Mã giảm giá đã hết hạn sử dụng"
        )
        
    return promo


@app.exception_handler(HTTPException)
def error_handler(request: Request, exc: HTTPException):
    error_envelope = {
        "statusCode": exc.status_code,
        "data": None,
        "error": exc.detail,
        "message": "Failed",
        "timestamp": datetime.now().isoformat(),
        "path": request.url.path
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_envelope
    )