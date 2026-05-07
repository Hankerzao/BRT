from sqlmodel import SQLModel, create_engine, Session

# 使用 SQLite 数据库作为本地测试
sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# echo=True 会在控制台打印底层转换的 SQL 语句，方便调试和展示
engine = create_engine(sqlite_url, echo=True)

def create_db_and_tables():
    # 自动根据 Model 生成数据表
    SQLModel.metadata.create_all(engine)

def get_session():
    # 供 FastAPI 依赖注入使用的数据库 Session 生成器
    with Session(engine) as session:
        yield session