"""数据模型定义"""
from typing import List, Optional, Any, Dict
from enum import IntEnum
import time


class MusicPlatform(IntEnum):
    """音乐平台枚举"""
    NETEASE = 0  # 网易云音乐
    QQ = 1       # QQ音乐


class SearchType(IntEnum):
    """搜索类型枚举"""
    SONG = 1      # 歌曲
    ALBUM = 10    # 专辑
    ARTIST = 100  # 歌手
    PLAYLIST = 1000  # 歌单


class LyricFormat(IntEnum):
    """歌词格式枚举"""
    LRC = 1  # LRC格式
    SRT = 2  # SRT格式
    TXT = 3  # 纯文本格式


class BaseResponse:
    """基础响应模型"""
    
    def __init__(self, code: int = 200, message: str = "success", data: Any = None):
        self.code = code
        self.message = message
        self.data = data
        self.timestamp = int(time.time())
    
    def dict(self):
        return {
            "code": self.code,
            "message": self.message,
            "data": self.data,
            "timestamp": self.timestamp
        }


class SongInfo:
    """歌曲信息模型"""
    
    def __init__(
        self,
        id: str,
        name: str,
        artist: str,
        album: str = "",
        duration: int = 0,
        platform: int = 1,
        platform_name: str = "",
        cover_url: str = ""
    ):
        self.id = id
        self.name = name
        self.artist = artist
        self.album = album
        self.duration = duration
        self.platform = platform
        self.platform_name = platform_name
        self.cover_url = cover_url
    
    def dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "artist": self.artist,
            "album": self.album,
            "duration": self.duration,
            "platform": self.platform,
            "platform_name": self.platform_name,
            "cover_url": self.cover_url
        }


class LyricLine:
    """歌词行模型"""
    
    def __init__(self, time: float, text: str, translation: Optional[str] = None):
        self.time = time
        self.text = text
        self.translation = translation
    
    def dict(self):
        return {
            "time": self.time,
            "text": self.text,
            "translation": self.translation
        }


class LyricInfo:
    """歌词信息模型"""
    
    def __init__(
        self,
        song_id: str,
        song_name: str = "",
        artist: str = "",
        platform: int = 1,
        platform_name: str = "",
        has_lyric: bool = False,
        has_translation: bool = False,
        lyrics: List[LyricLine] = None,
        raw_lyric: str = "",
        translated_lyric: Optional[str] = None
    ):
        self.song_id = song_id
        self.song_name = song_name
        self.artist = artist
        self.platform = platform
        self.platform_name = platform_name
        self.has_lyric = has_lyric
        self.has_translation = has_translation
        self.lyrics = lyrics or []
        self.raw_lyric = raw_lyric
        self.translated_lyric = translated_lyric
    
    def dict(self):
        return {
            "song_id": self.song_id,
            "song_name": self.song_name,
            "artist": self.artist,
            "platform": self.platform,
            "platform_name": self.platform_name,
            "has_lyric": self.has_lyric,
            "has_translation": self.has_translation,
            "lyrics": [lyric.dict() for lyric in self.lyrics],
            "raw_lyric": self.raw_lyric,
            "translated_lyric": self.translated_lyric
        }


class SearchRequest:
    """搜索请求模型"""
    
    def __init__(
        self,
        name: str,
        source: int = 1,
        limit: int = 20,
        offset: int = 0,
        search_type: int = 1
    ):
        self.name = name
        self.source = source
        self.limit = min(limit, 100)  # 限制最大100
        self.offset = max(offset, 0)  # 确保非负
        self.search_type = search_type


class LyricRequest:
    """歌词请求模型"""
    
    def __init__(
        self,
        id: str,
        source: int = 1,
        format: int = 1,
        include_translation: bool = True
    ):
        self.id = id
        self.source = source
        self.format = format
        self.include_translation = include_translation


class SearchResponse:
    """搜索响应模型"""
    
    def __init__(
        self,
        songs: List[SongInfo],
        total: int,
        limit: int,
        offset: int,
        platform: int,
        platform_name: str,
        keyword: str
    ):
        self.songs = songs
        self.total = total
        self.limit = limit
        self.offset = offset
        self.platform = platform
        self.platform_name = platform_name
        self.keyword = keyword
    
    def dict(self):
        return {
            "songs": [song.dict() for song in self.songs],
            "total": self.total,
            "limit": self.limit,
            "offset": self.offset,
            "platform": self.platform,
            "platform_name": self.platform_name,
            "keyword": self.keyword
        }


class LyricResponse:
    """歌词响应模型"""
    
    def __init__(self, lyric_info: LyricInfo):
        self.lyric_info = lyric_info
    
    def dict(self):
        return self.lyric_info.dict()


class ErrorResponse:
    """错误响应模型"""
    
    def __init__(self, code: int, message: str, data: Any = None):
        self.code = code
        self.message = message
        self.data = data
        self.timestamp = int(time.time())
    
    def dict(self):
        return {
            "code": self.code,
            "message": self.message,
            "data": self.data,
            "timestamp": self.timestamp
        }