"""
音乐服务基类
"""
import asyncio
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import httpx
from loguru import logger

from config import settings
from models import SongInfo, LyricInfo, MusicPlatform

# 默认请求头
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache"
}


class BaseMusicService(ABC):
    """音乐服务基类"""
    
    def __init__(self):
        self.platform: MusicPlatform = None
        self.platform_name: str = ""
        self.base_url: str = ""
        self.api_url: str = ""
        self.headers: Dict[str, str] = DEFAULT_HEADERS.copy()
        
        # HTTP客户端配置
        self.timeout = httpx.Timeout(settings.REQUEST_TIMEOUT)
        self.limits = httpx.Limits(max_keepalive_connections=20, max_connections=100)
    
    async def _make_request(
        self, 
        method: str, 
        url: str, 
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        retries: int = None
    ) -> Optional[Dict[str, Any]]:
        """发送HTTP请求"""
        if retries is None:
            retries = settings.MAX_RETRIES
        
        request_headers = self.headers.copy()
        if headers:
            request_headers.update(headers)
        
        # 为网易云音乐添加特殊请求头
        if "music.163.com" in url:
            request_headers.update({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
                "Referer": "https://music.163.com",
                "Content-Type": "application/x-www-form-urlencoded",
                "Cookie": "_ntes_nnid=7eced200af0c57014de80a8c72d2ca64,1640321011735; _ntes_nuid=7eced200af0c57014de80a8c72d2ca64; NMTID=00OjWcXIdIdUiM1X2jVZtI7ITQdJOAAAAGBMVdQ0g; WEVNSM=1.0.0; WNMCID=gjysgx.1640321012231.01.0; WM_NI=pwg4IjGzlVKdqTWoqjd%2BqmdHdQWRQo38yTH84zq6aW8v7QudhqOZArGhIqThkVg4AXWTZCY5GwtgRHr0MAJ7qhIizl7jiw0xuQPsPr2AlCXxsgK5mriDxy%2BglqXlYeL7emY%3D; WM_NIKE=9ca17ae2e6ffcda170e2e6eed8d27392bb96dae27288b88fa7d45e928b8b86d24b9592e5bab340bab597d1f92af0fea7c3b92aa5eafad7db41b7a9989bf54e85b9a7a4c53eaeafbf92bc44a88f99b3d465f1e8b7b5cb34f8a6bfd7e45dfcaaf9b2f870acaf81bbc47a85b88792d764a98aa9d5c454958c96a4dc3f85a9bc88d144b2f083a2c93db3b8878af968f5b6a798b374b78fa094d37af29fa4a4db74b1b985d6f07aab9cb89aaa6db0af988ddc6f90e9ab8edc37e2a3; WM_TID=HPe7Itd%2FDTJAERBQUReDRSI%2BIhtmhZk2; ntes_utid=tid._.h1gWdlstPMFEFkUUBRfWQHNvI15njExW._.0; _iuqxldmzr_=32; __snaker__id=ILVuFLrkTcaijdT7; gdxidpyhxdE=Orl5Qx1UBKD%2BdvmJNH%2F%2F%2Bv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrIwYFjNH%2BpbI%2Bq1NLicKMk%2F%2Bv2Zv2Z%2FfVqiI%2F%2FQhHCOwE%2Bfn%2BoZjrI"
            })
        
        for attempt in range(retries + 1):
            try:
                async with httpx.AsyncClient(
                    timeout=self.timeout,
                    limits=self.limits,
                    headers=request_headers,
                    verify=False  # 禁用SSL证书验证
                ) as client:
                    response = await client.request(
                        method=method,
                        url=url,
                        params=params,
                        data=data
                    )
                    
                    response.raise_for_status()
                    
                    # 尝试解析JSON
                    try:
                        return response.json()
                    except Exception:
                        logger.warning(f"Failed to parse JSON response from {url}")
                        return {"text": response.text}
                        
            except httpx.TimeoutException:
                logger.warning(f"Request timeout for {url}, attempt {attempt + 1}/{retries + 1}")
                if attempt == retries:
                    raise
                await asyncio.sleep(1 * (attempt + 1))  # 指数退避
                
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error {e.response.status_code} for {url}")
                if e.response.status_code in [404, 403]:
                    # 对于客户端错误，不重试
                    return None
                if attempt == retries:
                    raise
                await asyncio.sleep(1 * (attempt + 1))
                
            except Exception as e:
                logger.error(f"Request failed for {url}: {str(e)}")
                if attempt == retries:
                    raise
                await asyncio.sleep(1 * (attempt + 1))
        
        return None
    
    @abstractmethod
    async def search_songs(
        self, 
        keyword: str, 
        limit: int = 20, 
        offset: int = 0
    ) -> List[SongInfo]:
        """搜索歌曲"""
        pass
    
    @abstractmethod
    async def get_song_info(self, song_id: str) -> Optional[SongInfo]:
        """获取歌曲信息"""
        pass
    
    @abstractmethod
    async def get_lyrics(self, song_id: str) -> Optional[LyricInfo]:
        """获取歌词"""
        pass
    
    def _create_song_info(
        self,
        song_id: str,
        name: str,
        artist: str,
        album: str = "",
        duration: Optional[int] = None,
        cover_url: Optional[str] = None,
        play_url: Optional[str] = None
    ) -> SongInfo:
        """创建歌曲信息对象"""
        return SongInfo(
            id=song_id,
            name=name,
            artist=artist,
            album=album,
            duration=duration or 0,
            platform=self.platform.value,
            platform_name=self.platform_name,
            cover_url=cover_url or ""
        )
    
    def _create_lyric_info(
        self,
        song_id: str,
        song_name: str,
        artist: str,
        has_lyric: bool = False,
        has_translation: bool = False,
        lyrics: Optional[List[Dict[str, Any]]] = None,
        raw_lyric: Optional[str] = None,
        translated_lyric: Optional[str] = None
    ) -> LyricInfo:
        """创建歌词信息对象"""
        # 将字典格式的歌词转换为LyricLine对象
        lyric_lines = []
        if lyrics:
            from models import LyricLine
            for lyric_dict in lyrics:
                lyric_lines.append(LyricLine(
                    time=lyric_dict.get("time", 0.0),
                    text=lyric_dict.get("text", ""),
                    translation=lyric_dict.get("translation")
                ))
        
        return LyricInfo(
            song_id=song_id,
            song_name=song_name,
            artist=artist,
            platform=self.platform.value,
            platform_name=self.platform_name,
            has_lyric=has_lyric,
            has_translation=has_translation,
            lyrics=lyric_lines,
            raw_lyric=raw_lyric,
            translated_lyric=translated_lyric
        )
    
    def _extract_artist_names(self, artists: List[Dict[str, Any]]) -> str:
        """提取艺术家姓名"""
        if not artists:
            return "未知艺术家"
        
        names = []
        for artist in artists:
            if isinstance(artist, dict):
                name = artist.get("name") or artist.get("singer") or artist.get("title")
                if name:
                    names.append(name)
            elif isinstance(artist, str):
                names.append(artist)
        
        return " / ".join(names) if names else "未知艺术家"
    
    def _safe_get(self, data: Dict[str, Any], *keys, default=None):
        """安全获取嵌套字典值"""
        current = data
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default
        return current