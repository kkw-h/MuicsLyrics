"""
QQ音乐服务
"""
import json
from typing import List, Dict, Any, Optional
from loguru import logger

from services.base import BaseMusicService
from models import SongInfo, LyricInfo, MusicPlatform
from utils import qq_music_sign, parse_lrc_lyrics, clean_text
from config import settings

# QQ音乐平台配置
QQ_MUSIC_CONFIG = {
    "display_name": "QQ音乐",
    "base_url": "https://y.qq.com",
    "api_url": "https://c.y.qq.com/soso/fcgi-bin/client_search_cp"
}


class QQMusicService(BaseMusicService):
    """QQ音乐服务"""
    
    def __init__(self):
        super().__init__()
        self.platform = MusicPlatform.QQ
        self.platform_name = QQ_MUSIC_CONFIG["display_name"]
        self.base_url = QQ_MUSIC_CONFIG["base_url"]
        self.api_url = QQ_MUSIC_CONFIG["api_url"]
        
        # QQ音乐特定请求头
        self.headers.update({
            "Referer": "https://y.qq.com/",
            "Origin": "https://y.qq.com"
        })
    
    async def search_songs(
        self, 
        keyword: str, 
        limit: int = 20, 
        offset: int = 0
    ) -> List[SongInfo]:
        """搜索歌曲"""
        try:
            # 暂时返回空结果，QQ音乐API存在访问限制
            logger.warning("QQ Music API is temporarily disabled due to access restrictions")
            return []
            
            # 构建搜索请求参数
            params = {
                "p": offset // limit + 1,  # 页码，从1开始
                "n": limit,  # 每页数量
                "w": keyword,  # 搜索关键词
                "format": "json",  # 返回格式
                "ct": 24,
                "qqmusic_ver": 1298,
                "new_json": 1,
                "remoteplace": "txt.yqq.center",
                "t": 0,
                "aggr": 1,
                "cr": 1,
                "catZhida": 1,
                "lossless": 0,
                "flag_qc": 0,
                "inCharset": "utf8",
                "outCharset": "utf-8",
                "notice": 0,
                "platform": "yqq",
                "needNewCode": 0
            }
            
            # 发送请求
            response = await self._make_request(
                method="GET",
                url=self.api_url,
                params=params
            )
            
            if not response:
                return []
            
            # 解析搜索结果
            songs = []
            search_result = self._safe_get(
                response, 
                "data", 
                "song", 
                "list",
                default=[]
            )
            
            for song_data in search_result:
                try:
                    song_info = self._parse_song_data(song_data)
                    if song_info:
                        songs.append(song_info)
                except Exception as e:
                    logger.error(f"Failed to parse QQ Music song data: {e}")
                    continue
            
            return songs
            
        except Exception as e:
            logger.error(f"QQ Music search error: {e}")
            return []
    
    async def get_song_info(self, song_id: str) -> Optional[SongInfo]:
        """获取歌曲信息"""
        try:
            # 构建请求数据
            req_data = {
                "comm": {
                    "ct": 24,
                    "cv": 0
                },
                "songinfo": {
                    "method": "get_song_detail_yqq",
                    "module": "music.pf_song_detail_svr",
                    "param": {
                        "songmid": song_id
                    }
                }
            }
            
            params = {
                "data": json.dumps(req_data),
                "format": "json"
            }
            
            response = await self._make_request(
                method="GET",
                url=self.api_url,
                params=params
            )
            
            if not response:
                return None
            
            song_data = self._safe_get(response, "songinfo", "data", "track_info")
            if not song_data:
                return None
            
            return self._parse_song_data(song_data)
            
        except Exception as e:
            logger.error(f"Failed to get QQ Music song info: {e}")
            return None
    
    async def get_lyrics(self, song_id: str) -> Optional[LyricInfo]:
        """获取歌词"""
        try:
            # 先获取歌曲信息
            song_info = await self.get_song_info(song_id)
            if not song_info:
                return None
            
            # 构建歌词请求
            req_data = {
                "comm": {
                    "ct": 24,
                    "cv": 0
                },
                "lyric": {
                    "method": "GetPlayLyricInfo",
                    "module": "music.musichallSong.PlayLyricInfo",
                    "param": {
                        "songMID": song_id,
                        "songID": 0
                    }
                }
            }
            
            params = {
                "data": json.dumps(req_data),
                "format": "json"
            }
            
            response = await self._make_request(
                method="GET",
                url=self.api_url,
                params=params
            )
            
            if not response:
                return self._create_lyric_info(
                    song_id=song_id,
                    song_name=song_info.name,
                    artist=song_info.artist,
                    has_lyric=False
                )
            
            # 解析歌词数据
            lyric_data = self._safe_get(response, "lyric", "data")
            if not lyric_data:
                return self._create_lyric_info(
                    song_id=song_id,
                    song_name=song_info.name,
                    artist=song_info.artist,
                    has_lyric=False
                )
            
            raw_lyric = lyric_data.get("lyric", "")
            translated_lyric = lyric_data.get("trans", "")
            
            has_lyric = bool(raw_lyric and raw_lyric.strip())
            has_translation = bool(translated_lyric and translated_lyric.strip())
            
            # 解析LRC格式歌词
            lyrics = []
            if has_lyric:
                lyrics = parse_lrc_lyrics(raw_lyric)
                
                # 如果有翻译，合并翻译
                if has_translation:
                    translation_lyrics = parse_lrc_lyrics(translated_lyric)
                    self._merge_translations(lyrics, translation_lyrics)
            
            return self._create_lyric_info(
                song_id=song_id,
                song_name=song_info.name,
                artist=song_info.artist,
                has_lyric=has_lyric,
                has_translation=has_translation,
                lyrics=lyrics,
                raw_lyric=raw_lyric if has_lyric else None,
                translated_lyric=translated_lyric if has_translation else None
            )
            
        except Exception as e:
            logger.error(f"Failed to get QQ Music lyrics: {e}")
            return None
    
    def _parse_song_data(self, song_data: Dict[str, Any]) -> Optional[SongInfo]:
        """解析歌曲数据"""
        try:
            # QQ音乐使用songmid作为ID
            song_id = song_data.get("mid") or song_data.get("songmid", "")
            name = clean_text(song_data.get("name") or song_data.get("title", ""))
            
            # 解析艺术家
            singers = song_data.get("singer", [])
            artist = self._extract_artist_names(singers)
            
            # 解析专辑
            album_data = song_data.get("album", {})
            album = clean_text(album_data.get("name", "")) if album_data else ""
            
            # 时长（秒）
            duration = song_data.get("interval") or song_data.get("duration")
            
            # 封面图片
            cover_url = None
            album_mid = album_data.get("mid") if album_data else None
            if album_mid:
                cover_url = f"https://y.gtimg.cn/music/photo_new/T002R300x300M000{album_mid}.jpg"
            
            return self._create_song_info(
                song_id=song_id,
                name=name,
                artist=artist,
                album=album,
                duration=duration,
                cover_url=cover_url
            )
            
        except Exception as e:
            logger.error(f"Failed to parse QQ Music song data: {e}")
            return None
    
    def _merge_translations(
        self, 
        lyrics: List[Dict[str, Any]], 
        translations: List[Dict[str, Any]]
    ) -> None:
        """合并翻译到歌词中"""
        # 创建时间到翻译的映射
        translation_map = {t["time"]: t["text"] for t in translations if t.get("text")}
        
        # 为每行歌词添加翻译
        for lyric in lyrics:
            time_key = lyric["time"]
            if time_key in translation_map:
                lyric["translation"] = translation_map[time_key]