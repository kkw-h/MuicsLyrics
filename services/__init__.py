"""
音乐服务模块
"""
from .base import BaseMusicService
from .netease import NeteaseService
from .qq_music import QQMusicService

__all__ = [
    "BaseMusicService",
    "NeteaseService", 
    "QQMusicService"
]