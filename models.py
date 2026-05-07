from sqlmodel import SQLModel, Field
from datetime import date, datetime
from typing import Optional


# ==========================================
# 1. 数据库模型 (Database Model - SQLAlchemy)
# ==========================================
class InspectionRecord(SQLModel, table=True):
    __tablename__ = "inspection_records"

    # --- 题目要求的业务字段 ---
    inspection_date: date
    team_id: int = Field(foreign_key="team.id", description="施工队编号(外键)")
    area_id: int = Field(foreign_key="area.id", description="采区编号(外键)")
    shift: str = Field(description="班组")
    is_safe: bool = Field(description="判定结果: True为安全, False为违规(有火)")

    # --- 工程师自行设计的管理字段 ---
    id: Optional[int] = Field(default=None, primary_key=True, description="主键自增ID")
    photo_path: str = Field(description="图片在服务器上的物理存储路径")
    created_at: datetime = Field(default_factory=datetime.now, description="记录创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="记录更新时间")


# (占位符) 真实的业务中还会有Team和Area表，这里为了不偏题简略带过
class Team(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str


class Area(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str


# ==========================================
# 2. API 响应规范模型 (Pydantic Schema)
# ==========================================
class InspectionResponse(SQLModel):
    id: int
    inspection_date: date
    team_id: int
    area_id: int
    shift: str
    is_safe: bool
    photo_path: str
    created_at: datetime