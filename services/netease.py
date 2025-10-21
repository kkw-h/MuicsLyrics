"""
网易云音乐服务
"""
import json
from typing import List, Dict, Any, Optional
from loguru import logger

from services.base import BaseMusicService
from models import SongInfo, LyricInfo, MusicPlatform
from utils import netease_encrypt_params, parse_lrc_lyrics, clean_text
from config import settings

# 网易云音乐平台配置
NETEASE_CONFIG = {
    "display_name": "网易云音乐",
    "base_url": "https://ncm.zhenxin.me",  # 使用可用的网易云音乐API服务
    "api_url": "https://ncm.zhenxin.me"
}


class NeteaseService(BaseMusicService):
    """网易云音乐服务"""
    
    def __init__(self):
        super().__init__()
        self.platform = MusicPlatform.NETEASE
        self.platform_name = NETEASE_CONFIG["display_name"]
        # 使用可用的公开API服务
        self.base_url = "https://ncm.zhenxin.me"
        self.api_url = "https://ncm.zhenxin.me"
        
        # 网易云音乐特定请求头
        self.headers.update({
            "Referer": "https://music.163.com/",
            "Origin": "https://music.163.com"
        })
    
    async def search_songs(
        self, 
        keyword: str, 
        limit: int = 20, 
        offset: int = 0
    ) -> List[SongInfo]:
        """搜索歌曲"""
        try:
            # 从Cookie中提取csrf_token (使用__csrf参数)
            csrf_token = "459aead24d33a549"  # 使用一个固定的csrf_token
            
            # 构建搜索参数 - 使用公开API的参数格式
            params = {
                "keywords": keyword,
                "type": 1,  # 1表示单曲
                "limit": limit,
                "offset": offset
            }
            
            # 加密参数 - 对于简单接口可能不需要加密
            # encrypted_params = netease_encrypt_params(params)
            # print(encrypted_params)
            
            # 使用公开API服务的搜索接口
            url = f"{self.base_url}/search"
            response = await self._make_request(
                method="GET",
                url=url,
                params=params
            )
            
            if not response or response.get("code") != 200:
                logger.warning(f"Netease search failed: {response}")
                return []
            
            # 解析搜索结果
            songs = []
            result = response.get("result", {})
            song_list = result.get("songs", [])
            
            for song_data in song_list:
                try:
                    song_info = self._parse_song_data(song_data)
                    if song_info:
                        songs.append(song_info)
                except Exception as e:
                    logger.error(f"Failed to parse song data: {e}")
                    continue
            
            return songs
            
        except Exception as e:
            logger.error(f"Netease search error: {e}")
            return []
    
    async def get_song_info(self, song_id: str) -> Optional[SongInfo]:
        """获取歌曲信息"""
        try:
            # 发送请求
            url = f"{self.base_url}/song/detail"
            response = await self._make_request(
                method="GET",
                url=url,
                params={"ids": song_id}
            )
            
            if not response or response.get("code") != 200:
                return None
            
            songs = response.get("songs", [])
            if not songs:
                return None
            
            return self._parse_song_data(songs[0])
            
        except Exception as e:
            logger.error(f"Failed to get Netease song info: {e}")
            return None
    
    async def get_lyrics(self, song_id: str) -> Optional[LyricInfo]:
        """获取歌词"""
        try:
            # 先获取歌曲信息
            song_info = await self.get_song_info(song_id)
            if not song_info:
                return None
            
            # 发送请求
            url = f"{self.base_url}/lyric"
            response = await self._make_request(
                method="GET",
                url=url,
                params={"id": song_id}
            )
            
            if not response or response.get("code") != 200:
                # 返回无歌词的信息
                return self._create_lyric_info(
                    song_id=song_id,
                    song_name=song_info.name,
                    artist=song_info.artist,
                    has_lyric=False
                )
            
            # 解析歌词
            raw_lyric = response.get("lrc", {}).get("lyric", "")
            translated_lyric = response.get("tlyric", {}).get("lyric", "")
            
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
            logger.error(f"Failed to get Netease lyrics: {e}")
            return None
    
    def _parse_song_data(self, song_data: Dict[str, Any]) -> Optional[SongInfo]:
        """解析歌曲数据"""
        try:
            song_id = str(song_data.get("id", ""))
            name = clean_text(song_data.get("name", ""))
            
            # 解析艺术家
            artists = song_data.get("ar", []) or song_data.get("artists", [])
            artist = self._extract_artist_names(artists)
            
            # 解析专辑
            album_data = song_data.get("al", {}) or song_data.get("album", {})
            album = clean_text(album_data.get("name", "")) if album_data else ""
            
            # 时长（毫秒转秒）
            duration = song_data.get("dt")
            if duration:
                duration = duration // 1000
            
            # 封面图片
            cover_url = None
            if album_data and album_data.get("picUrl"):
                cover_url = album_data["picUrl"]
            
            return self._create_song_info(
                song_id=song_id,
                name=name,
                artist=artist,
                album=album,
                duration=duration,
                cover_url=cover_url
            )
            
        except Exception as e:
            logger.error(f"Failed to parse Netease song data: {e}")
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