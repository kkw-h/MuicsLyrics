"""FastAPI主应用"""
import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
import time

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import settings
from models import BaseResponse, ErrorResponse
from api import router


# 配置日志
def setup_logging():
    """配置日志"""
    # 移除默认处理器
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stdout,
        level=settings.LOG_LEVEL,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True
    )
    
    # 添加文件输出
    log_dir = Path(settings.LOG_FILE).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        settings.LOG_FILE,
        level=settings.LOG_LEVEL,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="10 MB",
        retention="7 days",
        compression="zip"
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    setup_logging()
    logger.info("🚀 Music Lyrics API 启动中...")
    logger.info(f"📝 日志级别: {settings.LOG_LEVEL}")
    logger.info(f"🌐 服务地址: http://{settings.HOST}:{settings.PORT}")
    logger.info(f"📚 API文档: http://{settings.HOST}:{settings.PORT}/docs")
    
    yield
    
    # 关闭时执行
    logger.info("👋 Music Lyrics API 已关闭")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """记录请求日志"""
    start_time = time.time()
    
    # 记录请求信息
    logger.info(f"📥 {request.method} {request.url}")
    
    # 处理请求
    response = await call_next(request)
    
    # 计算处理时间
    process_time = time.time() - start_time
    
    # 记录响应信息
    logger.info(f"📤 {request.method} {request.url} - {response.status_code} - {process_time:.3f}s")
    
    return response


# 全局异常处理器
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP异常处理"""
    logger.warning(f"❌ HTTP异常: {exc.status_code} - {exc.detail}")
    
    error_response = ErrorResponse(
        code=exc.status_code,
        message=exc.detail,
        data={"path": str(request.url)}
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict()
    )





@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """通用异常处理"""
    logger.error(f"💥 服务器错误: {str(exc)}")
    
    error_response = ErrorResponse(
        code=500,
        message="服务器内部错误",
        data={"path": str(request.url), "error": str(exc) if settings.DEBUG else None}
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response.dict()
    )


# 注册路由
app.include_router(router, prefix=settings.API_PREFIX)


# 根路径
@app.get("/", response_model=None)
async def root():
    """根路径"""
    response = BaseResponse(
        message="Welcome to Music Lyrics API",
        data={
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "description": settings.APP_DESCRIPTION,
            "docs": "/docs",
            "redoc": "/redoc"
        }
    )
    return response.dict()


# 健康检查
@app.get("/health", response_model=None)
async def health_check():
    """健康检查"""
    response = BaseResponse(
        message="API is healthy",
        data={
            "status": "ok",
            "version": settings.APP_VERSION,
            "timestamp": int(time.time())
        }
    )
    return response.dict()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )