基于您的需求分析和架构设计，我为您精选了 5 个核心代码模块。这些模块构成了 FastAPI 后端服务的骨架，涵盖了配置管理、数据库连接、安全认证、统一响应处理以及核心业务逻辑实现。

### 模块 1: 全局配置管理 (Configuration Management)
**描述**: 负责管理应用的所有环境变量配置，包括数据库连接、JWT 密钥、Redis 地址等。使用 `pydantic` 进行类型验证，确保配置项的完整性和正确性，支持从环境变量加载，符合 12-Factor App 原则。

**文件路径**: `core/config/settings.py`

```python
import os
from functools import lru_cache
from typing import List

from pydantic import BaseSettings, Field

class Settings(BaseSettings):
    """应用全局配置类"""
    
    # 应用基础信息
    APP_NAME: str = "FastAPI REST Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    
    # 数据库配置 (PostgreSQL)
    DATABASE_URL: str = Field(
        default="postgresql://user:password@localhost:5432/dbname",
        description="PostgreSQL 连接字符串"
    )
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # JWT 认证配置
    SECRET_KEY: str = Field(
        default="your-super-secret-key-change-in-production",
        description="JWT 签名密钥，生产环境必须更换"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis 配置 (缓存)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_URL: str = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
    
    # 安全设置
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        description="允许跨域请求的源列表"
    )
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings():
    """获取单例配置实例，避免重复初始化"""
    return Settings()

settings = get_settings()
```

**依赖项**:
- `pydantic`
- `python-dotenv` (可选，用于加载 .env 文件)

---

### 模块 2: 数据库连接与模型基类 (Database Connection & Base Models)
**描述**: 封装 SQLAlchemy 异步会话管理，实现数据库连接池配置。定义所有 ORM 模型的基类，包含通用字段（如创建时间、更新时间）和审计逻辑，确保数据一致性和可追溯性。

**文件路径**: `core/database/session.py`

```python
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy.sql import func
from datetime import datetime

from core.config import settings

# 创建异步引擎
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,  # 自动检测连接是否存活
    pool_recycle=3600,
)

# 会话工厂
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# 声明基类
Base = declarative_base()

class TimestampMixin:
    """时间戳混入类，自动管理创建和更新时间"""
    created_at: Mapped[datetime] = mapped_column(
        default=func.now(),
        nullable=False,
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
        server_default=func.now()
    )

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """依赖注入：提供数据库会话"""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def init_db():
    """初始化数据库表结构"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
```

**依赖项**:
- `sqlalchemy` (>= 2.0)
- `asyncpg` (PostgreSQL 异步驱动)

---

### 模块 3: 安全认证与授权 (Security & Authentication)
**描述**: 实现基于 JWT 的无状态认证机制。包含密码哈希（BCrypt）、Token 生成与验证逻辑，以及自定义的 OAuth2 依赖项，用于保护受保护的 API 端点。

**文件路径**: `core/security/auth.py`

```python
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.database.session import get_db
# 假设 models 中定义了 User 模型，此处需实际导入
# from models.user import User 

# 密码哈希上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 配置
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证明文密码与哈希密码是否匹配"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """生成 JWT Access Token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
):
    """
    依赖项：验证 Token 并获取当前用户
    若 Token 无效，抛出 401 错误
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # 实际项目中需查询数据库获取用户对象
    # user = await db.get(User, user_id)
    # if user is None:
    #     raise credentials_exception
    # return user
    
    # 模拟返回用户数据
    return {"id": user_id, "username": "mock_user"}
```

**依赖项**:
- `python-jose`
- `passlib`
- `bcrypt`

---

### 模块 4: 统一响应与异常处理 (Unified Response & Exception Handling)
**描述**: 定义标准化的 API 响应格式（包含 status_code, data, message, timestamp），并注册全局异常处理器，将各种异常转换为统一的 JSON 格式返回，提升前端对接体验和错误排查效率。

**文件路径**: `core/responses/handlers.py`

```python
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from jose import JWTError

class StandardResponse(BaseModel):
    """统一响应模型"""
    status_code: int
    message: str
    data: Optional[Any] = None
    timestamp: datetime

class ErrorResponse(BaseModel):
    """错误响应模型"""
    status_code: int
    message: str
    detail: Optional[str] = None
    timestamp: datetime

def create_success_response(
    message: str = "Success",
    data: Any = None,
    status_code: int = status.HTTP_200_OK
) -> StandardResponse:
    return StandardResponse(
        status_code=status_code,
        message=message,
        data=data,
        timestamp=datetime.utcnow()
    )

def create_error_response(
    message: str,
    detail: str = None,
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
) -> ErrorResponse:
    return ErrorResponse(
        status_code=status_code,
        message=message,
        detail=detail,
        timestamp=datetime.utcnow()
    )

# 全局异常处理器

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """处理 Pydantic 验证错误"""
    errors = []
    for error in exc.errors():
        errors.append(f"{error['loc']}: {error['msg']}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status_code": status.HTTP_422_UNPROCESSABLE_ENTITY,
            "message": "Validation error",
            "detail": "; ".join(errors),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

async def jwt_exception_handler(request: Request, exc: JWTError):
    """处理 JWT 相关错误"""
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={
            "status_code": status.HTTP_401_UNAUTHORIZED,
            "message": "Invalid or expired token",
            "detail": str(exc),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

async def database_exception_handler(request: Request, exc: SQLAlchemyError):
    """处理数据库异常"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": "Database error occurred",
            "detail": "Internal server error", # 生产环境不应暴露具体 SQL 错误
            "timestamp": datetime.utcnow().isoformat()
        }
    )

async def general_exception_handler(request: Request, exc: Exception):
    """处理未捕获的通用异常"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": "An unexpected error occurred",
            "detail": str(exc),
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

**依赖项**:
- `fastapi`
- `pydantic`
- `sqlalchemy`
- `python-jose`

---

### 模块 5: 资源服务层 (Resource Service Layer)
**描述**: 实现核心业务逻辑层（Service Layer），处理数据的增删改查（CRUD）、分页、过滤和排序逻辑。该层与数据库直接交互，但不包含 HTTP 请求/响应逻辑，确保业务逻辑的纯净和可测试性。

**文件路径**: `services/resource_service.py`

```python
from typing import List, Optional
from sqlalchemy import select, func, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from core.config import settings
from models.resource import Resource  # 假设已定义 Resource 模型
from schemas.resource import ResourceCreate, ResourceUpdate, ResourceResponse

class ResourceService:
    """资源业务逻辑服务类"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_resources(
        self,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        status_filter: Optional[str] = None
    ) -> dict:
        """
        获取资源列表，支持分页、排序和过滤
        返回格式：{"items": [...], "total": int, "page": int, "page_size": int}
        """
        query = select(Resource)
        
        # 过滤逻辑
        if status_filter:
            query = query.filter(Resource.status == status_filter)
        
        # 排序逻辑
        order_by = desc(Resource.created_at)
        if sort_order == "asc":
            order_by = asc(Resource.created_at)
        if sort_by and hasattr(Resource, sort_by):
            order_by = desc(getattr(Resource, sort_by)) if sort_order == "desc" else asc(getattr(Resource, sort_by))
            
        query = query.order_by(order_by)
        
        # 计算总数
        count_query = select(func.count()).select_from(query.subquery())
        total = (await self.db.execute(count_query)).scalar()
        
        # 分页
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        result = await self.db.execute(query)
        items = result.scalars().all()
        
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def get_resource(self, resource_id: int) -> Optional[Resource]:
        """获取单个资源"""
        result = await self.db.execute(
            select(Resource).where(Resource.id == resource_id)
        )
        return result.scalar_one_or_none()

    async def create_resource(self, schema: ResourceCreate) -> Resource:
        """创建新资源"""
        # 数据清理和验证逻辑可在 schema 中处理，此处做额外业务校验
        db_resource = Resource(**schema.model_dump())
        self.db.add(db_resource)
        await self.db.flush()
        await self.db.refresh(db_resource)
        return db_resource

    async def update_resource(self, resource_id: int, schema: ResourceUpdate) -> Optional[Resource]:
        """更新资源"""
        db_resource = await self.get_resource(resource_id)
        if not db_resource:
            return None
        
        update_data = schema.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_resource, field, value)
        
        await self.db.flush()
        await self.db.refresh(db_resource)
        return db_resource

    async def delete_resource(self, resource_id: int) -> bool:
        """删除资源"""
        db_resource = await self.get_resource(resource_id)
        if not db_resource:
            return False
        
        await self.db.delete(db_resource)
        await self.db.flush()
        return True
```

**依赖项**:
- `sqlalchemy`
- `pydantic`
- `typing`

### 总结
这 5 个模块构成了一个健壮、可扩展的 FastAPI 后端核心：
1.  **配置模块**确保环境隔离和安全性。
2.  **数据库模块**提供高效的异步连接管理和通用模型基类。
3.  **安全模块**实现了标准化的 JWT 认证流程。
4.  **响应模块**统一了 API 交互格式和错误处理，提升前端体验。
5.  **服务模块**将业务逻辑与控制器分离，支持复杂的查询和数据处理。

这些代码遵循了 Python 和 FastAPI 的最佳实践，易于集成到 Docker 和 Kubernetes 环境中，并支持后续的监控和日志扩展。