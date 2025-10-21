"""配置文件"""
import os
from typing import Dict, Any


class Settings:
    """应用配置类"""
    
    # 应用配置
    APP_NAME: str = os.getenv("APP_NAME", "Music Lyrics API")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    APP_DESCRIPTION: str = os.getenv("APP_DESCRIPTION", "高效稳定的音乐歌词获取API")
    
    # 服务器配置
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # API配置
    API_PREFIX: str = os.getenv("API_PREFIX", "/api/v1")
    
    # 请求配置
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    
    # 缓存配置
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "3600"))
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/app.log")
    
    # 网易云音乐配置
    NETEASE_BASE_URL: str = os.getenv("NETEASE_BASE_URL", "https://music.163.com")
    NETEASE_API_URL: str = os.getenv("NETEASE_API_URL", "https://music.163.com/api")
    
    # QQ音乐配置
    QQ_MUSIC_BASE_URL: str = os.getenv("QQ_MUSIC_BASE_URL", "https://y.qq.com")
    QQ_MUSIC_API_URL: str = os.getenv("QQ_MUSIC_API_URL", "https://u.y.qq.com/cgi-bin/musicu.fcg")


# 创建配置实例
settings = Settings()

# 默认请求头
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

# 音乐平台映射
MUSIC_PLATFORMS: Dict[int, Dict[str, Any]] = {
    0: {
        "name": "netease",
        "display_name": "网易云音乐",
        "base_url": settings.NETEASE_BASE_URL,
        "api_url": settings.NETEASE_API_URL,
    },
    1: {
        "name": "qq",
        "display_name": "QQ音乐", 
        "base_url": settings.QQ_MUSIC_BASE_URL,
        "api_url": settings.QQ_MUSIC_API_URL,
    }
}