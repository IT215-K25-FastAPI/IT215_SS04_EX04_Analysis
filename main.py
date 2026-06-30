import re
import random
import string
from datetime import datetime
from typing import Optional

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator

app = FastAPI(title="API Đăng ký học viên")


class StudentRegister(BaseModel):
    full_name: str = Field(
        ..., min_length=3, description="Họ tên học viên, tối thiểu 3 ký tự"
    )
    email: EmailStr = Field(..., description="Email phải đúng định dạng")
    age: int = Field(..., ge=15, le=60, description="Tuổi từ 15 đến 60")
    phone: str = Field(..., description="Số điện thoại, 10-11 chữ số")
    course: str = Field(..., min_length=1, description="Khóa học đăng ký")
    note: Optional[str] = Field(
        default=None, max_length=200, description="Ghi chú, tối đa 200 ký tự"
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Họ tên phải có tối thiểu 3 ký tự và không được để trống")
        return " ".join(word.capitalize() for word in cleaned.split())

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("Số điện thoại chỉ được chứa chữ số")
        if not (10 <= len(value) <= 11):
            raise ValueError("Số điện thoại phải có độ dài từ 10 đến 11 số")
        return value

    @field_validator("course")
    @classmethod
    def validate_course(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not cleaned:
            raise ValueError("Khóa học không được để trống")
        return cleaned

    @field_validator("note")
    @classmethod
    def validate_note(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        cleaned = value.strip()
        if len(cleaned) > 200:
            raise ValueError("Ghi chú không được vượt quá 200 ký tự")
        return cleaned.lower()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = err["loc"][-1] if err["loc"] else "unknown"
        errors.append(
            {
                "field": field,
                "message": err["msg"],
            }
        )
    return JSONResponse(
        status_code=422,
        content={
            "message": "Dữ liệu đăng ký không hợp lệ",
            "errors": errors,
        },
    )


def generate_registration_code(course: str) -> str:
    now = datetime.now()
    date_part = now.strftime("%y%m")
    course_part = "".join(ch for ch in course.upper() if ch.isalnum())[:3] or "GEN"
    random_part = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"HV-{date_part}-{course_part}-{random_part}"


@app.post("/students/register")
def register_student(student: StudentRegister):
    registration_code = generate_registration_code(student.course)

    return {
        "message": "Đăng ký học viên thành công",
        "data": {
            "registration_code": registration_code,
            "full_name": student.full_name,
            "email": student.email,
            "age": student.age,
            "phone": student.phone,
            "course": student.course,
            "note": student.note,
        },
    }


@app.get("/")
def root():
    return {"message": "API đăng ký học viên đang hoạt động. Truy cập /docs để test."}
