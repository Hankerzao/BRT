import os
import shutil
from sqlmodel import Session, select
from fastapi import UploadFile
from datetime import date
from models import InspectionRecord
from typing import Optional

# ==========================================
# 🌟 这里真正引入模块一的 YOLO 深度学习模型
# ==========================================
from ultralytics import YOLO

print("⏳ 正在加载 YOLOv8 深度学习模型进内存...")
# 全局加载模型，这样每次传照片就不用重新读模型了，速度更快
yolo_model = YOLO('yolov8n.pt')


def run_deep_learning_model(file_path: str) -> bool:
    """
    题目要求：接收到照片后，调用深度学习模型进行判断（返回 True/False）
    """
    print(f"\n🧠 AI正在对接收到的照片进行推理: {file_path}")

    # 执行模块一的代码逻辑：置信度大于0.5才算火
    results = yolo_model(file_path, conf=0.5, verbose=False)
    boxes = results[0].boxes

    # 业务判断逻辑：
    if len(boxes) > 0:
        print("   🚨 判定结果：发现明火！状态 -> 不安全 (False)")
        return False  # 有火 = 不安全
    else:
        print("   ✅ 判定结果：未发现异常。状态 -> 安全 (True)")
        return True  # 没火 = 安全


# ==========================================
# 业务逻辑层 Service
# ==========================================
class InspectionService:
    @staticmethod
    def process_and_save_record(
            session: Session,
            inspection_date: date,
            team_id: int,
            area_id: int,
            shift: str,
            photo: UploadFile
    ) -> InspectionRecord:

        # 1. 接收照片并存入本地服务器
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, photo.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(photo.file, buffer)

        # 2. 🌟 核心要求：调用深度学习模型判断，返回 True/False
        is_safe = run_deep_learning_model(file_path)

        # 3. 将判断结果 (is_safe) 与其他字段存入数据库
        db_record = InspectionRecord(
            inspection_date=inspection_date,
            team_id=team_id,
            area_id=area_id,
            shift=shift,
            is_safe=is_safe,  # ⬅️ 自动填入 AI 模型给出的 True/False
            photo_path=file_path
        )
        session.add(db_record)
        session.commit()
        session.refresh(db_record)

        return db_record

    @staticmethod
    def get_records_with_filters(
            session: Session,
            skip: int = 0,
            limit: int = 10,
            team_id: Optional[int] = None,
            area_id: Optional[int] = None
    ):
        """分页与条件查询逻辑"""
        statement = select(InspectionRecord)
        if team_id is not None:
            statement = statement.where(InspectionRecord.team_id == team_id)
        if area_id is not None:
            statement = statement.where(InspectionRecord.area_id == area_id)

        statement = statement.offset(skip).limit(limit)
        return session.exec(statement).all()





'''import os
import shutil
from sqlmodel import Session, select
from fastapi import UploadFile
from datetime import date
from models import InspectionRecord
from typing import Optional


# 模拟调用模块一的 YOLOv8 模型
def mock_yolo_inference(file_path: str) -> bool:
    """
    假装调用了模块一的模型。
    如果是真实业务，这里会写:
    results = model(file_path)
    return len(results[0].boxes) == 0  # 没框表示没火=安全(True)
    """
    print(f"🧠 AI模型正在对图片 {file_path} 进行明火检测...")
    # 这里我们随机或者默认返回 True (安全)。你可以根据需要修改。
    return True


class InspectionService:
    @staticmethod
    def process_and_save_record(
            session: Session,
            inspection_date: date,
            team_id: int,
            area_id: int,
            shift: str,
            photo: UploadFile
    ) -> InspectionRecord:
        """
        业务逻辑1: 上传图片、调用模型、保存数据库
        """
        # 1. 保存图片到本地 uploads 文件夹
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, photo.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(photo.file, buffer)

        # 2. 调用深度学习模型获取判定结果
        is_safe = mock_yolo_inference(file_path)

        # 3. 存入数据库
        db_record = InspectionRecord(
            inspection_date=inspection_date,
            team_id=team_id,
            area_id=area_id,
            shift=shift,
            is_safe=is_safe,
            photo_path=file_path
        )
        session.add(db_record)
        session.commit()
        session.refresh(db_record)

        return db_record

    @staticmethod
    def get_records_with_filters(
            session: Session,
            skip: int = 0,
            limit: int = 10,
            team_id: Optional[int] = None,
            area_id: Optional[int] = None
    ):
        """
        业务逻辑2: 分页查询安全记录，支持施工队、采区多条件筛选
        """
        statement = select(InspectionRecord)

        # 动态拼接查询条件
        if team_id is not None:
            statement = statement.where(InspectionRecord.team_id == team_id)
        if area_id is not None:
            statement = statement.where(InspectionRecord.area_id == area_id)

        # 加上分页逻辑
        statement = statement.offset(skip).limit(limit)

        results = session.exec(statement).all()
        return results'''