from fastapi import FastAPI, Depends, Form, UploadFile, File
from sqlmodel import Session
from datetime import date
from typing import List, Optional

from database import create_db_and_tables, get_session
from models import InspectionResponse
from service import InspectionService

app = FastAPI(title="安防检测后端 API")
#  http://127.0.0.1:8000/docs#/

# 启动时自动建表
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.post("/api/inspections/upload", response_model=InspectionResponse)
def upload_inspection(
    # 因为涉及到文件上传，FastAPI 要求使用 Form 表单接收其他参数
    inspection_date: date = Form(...),
    team_id: int = Form(...),
    area_id: int = Form(...),
    shift: str = Form(...),
    photo: UploadFile = File(...),
    session: Session = Depends(get_session)
):
    """
    接口1：上传照片并执行安防检测
    """
    # 接口层坚决不写数据库逻辑，全权委托给 Service 层
    record = InspectionService.process_and_save_record(
        session=session,
        inspection_date=inspection_date,
        team_id=team_id,
        area_id=area_id,
        shift=shift,
        photo=photo
    )
    return record

@app.get("/api/inspections", response_model=List[InspectionResponse])
def get_inspections(
    skip: int = 0,
    limit: int = 10,
    team_id: Optional[int] = None,
    area_id: Optional[int] = None,
    session: Session = Depends(get_session)
):
    """
    接口2：分页查询，并支持按 team_id, area_id 筛选
    """
    # 调用 Service 层的查询逻辑
    records = InspectionService.get_records_with_filters(
        session=session,
        skip=skip,
        limit=limit,
        team_id=team_id,
        area_id=area_id
    )
    return records

if __name__ == "__main__":
    import uvicorn
    # 本地启动服务
    uvicorn.run(app, host="127.0.0.1", port=8000)