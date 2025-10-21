"""
API路由定义
"""
import asyncio
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Path
from loguru import logger

from models import (
    BaseResponse, SearchRequest, SearchResponse, LyricRequest, LyricResponse,
    SongInfo, ErrorResponse, MusicPlatform, SearchType, LyricFormat
)
from services import NeteaseService, QQMusicService
from utils import (
    validate_song_id, get_current_timestamp, 
    format_lyrics_to_srt, format_lyrics_to_lrc
)

# 音乐平台配置
MUSIC_PLATFORMS = {
    0: "网易云音乐",
    1: "QQ音乐"
}

# 创建路由器
router = APIRouter()

# 服务实例
netease_service = NeteaseService()
qq_music_service = QQMusicService()


def get_music_service(platform: int):
    """获取音乐服务实例"""
    if platform == MusicPlatform.NETEASE:
        return netease_service
    elif platform == MusicPlatform.QQ:
        return qq_music_service
    else:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的音乐平台: {platform}"
        )


@router.get("/test", response_model=None)
async def test_api():
    """测试接口"""
    response = BaseResponse(
        code=200,
        message="Hello World!",
        data={"status": "API is running"}
    )
    return response.dict()


@router.get("/platforms", response_model=None)
async def get_platforms():
    """获取支持的音乐平台列表"""
    response = BaseResponse(
        code=200,
        message="success",
        data={"platforms": MUSIC_PLATFORMS}
    )
    return response.dict()


@router.get("/search", response_model=None)
async def search_songs(
    name: str = Query(..., description="歌曲名称", min_length=1, max_length=100),
    source: Optional[int] = Query(1, description="音乐平台 (0: 网易云, 1: QQ音乐)"),
    limit: Optional[int] = Query(20, description="返回数量限制", ge=1, le=100),
    offset: Optional[int] = Query(0, description="偏移量", ge=0)
):
    """搜索歌曲"""
    try:
        # 验证平台参数
        if source not in [0, 1]:
            raise HTTPException(
                status_code=400,
                detail="source参数必须是0(网易云)或1(QQ音乐)"
            )
        
        # 获取对应的服务
        service = get_music_service(source)
        # 执行搜索
        songs = await service.search_songs(
            keyword=name,
            limit=limit,
            offset=offset
        )
        
        # 构建响应数据
        response = SearchResponse(
            songs=songs,
            total=len(songs),
            limit=limit,
            offset=offset,
            platform=source,
            platform_name=MUSIC_PLATFORMS[source],
            keyword=name
        )
        return response.dict()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"搜索失败: {str(e)}"
        )


@router.get("/listSong", response_model=None)
async def list_songs(
    name: str = Query(..., description="歌曲名称"),
    source: Optional[int] = Query(1, description="音乐平台 (0: 网易云, 1: QQ音乐)")
):
    """搜索歌曲 (兼容接口)"""
    return await search_songs(name=name, source=source, limit=20, offset=0)


@router.get("/lyrics", response_model=None)
async def get_lyrics(
    id: str = Query(..., description="歌曲ID"),
    source: Optional[int] = Query(1, description="音乐平台 (0: 网易云, 1: QQ音乐)"),
    format: Optional[int] = Query(1, description="歌词格式 (1: LRC, 2: SRT, 3: TXT)"),
    include_translation: Optional[bool] = Query(True, description="是否包含翻译")
):
    """获取歌词"""
    try:
        # 验证参数
        if source not in [0, 1]:
            raise HTTPException(
                status_code=400,
                detail="source参数必须是0(网易云)或1(QQ音乐)"
            )
        
        if format not in [1, 2, 3]:
            raise HTTPException(
                status_code=400,
                detail="format参数必须是1(LRC)、2(SRT)或3(TXT)"
            )
        
        if not validate_song_id(id, source):
            raise HTTPException(
                status_code=400,
                detail="无效的歌曲ID格式"
            )
        
        # 获取对应的服务
        service = get_music_service(source)
        
        # 获取歌词
        lyric_info = await service.get_lyrics(id)
        
        if not lyric_info:
            raise HTTPException(
                status_code=404,
                detail="歌曲未找到或无法获取歌词"
            )
        
        # 根据格式要求处理歌词
        if format == LyricFormat.LRC and lyric_info.lyrics:
            # LRC格式
            formatted_lyric = format_lyrics_to_lrc([lyric.dict() for lyric in lyric_info.lyrics])
            lyric_info.raw_lyric = formatted_lyric
        elif format == LyricFormat.SRT and lyric_info.lyrics:
            # SRT格式
            formatted_lyric = format_lyrics_to_srt([lyric.dict() for lyric in lyric_info.lyrics])
            lyric_info.raw_lyric = formatted_lyric
        elif format == LyricFormat.TXT and lyric_info.lyrics:
            # 纯文本格式
            text_lines = [lyric.text for lyric in lyric_info.lyrics if lyric.text]
            lyric_info.raw_lyric = "\n".join(text_lines)
        
        # 如果不需要翻译，移除翻译信息
        if not include_translation:
            lyric_info.has_translation = False
            lyric_info.translated_lyric = None
            # 移除每行歌词的翻译信息
            for lyric in lyric_info.lyrics:
                if hasattr(lyric, 'translation'):
                    lyric.translation = None
        
        return BaseResponse(
            code=200,
            message="success",
            data=lyric_info.dict()
        ).dict()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get lyrics error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取歌词失败: {str(e)}"
        )


@router.get("/getLyric", response_model=None)
async def get_lyric(
    id: str = Query(..., description="歌曲ID"),
    source: Optional[int] = Query(1, description="音乐平台 (0: 网易云, 1: QQ音乐)")
):
    """获取歌词 (兼容原API接口名称)"""
    return await get_lyrics(id=id, source=source)


@router.get("/song/{song_id}", response_model=None)
async def get_song_info(
    song_id: str,
    source: Optional[int] = Query(1, description="音乐平台 (0: 网易云, 1: QQ音乐)")
):
    """获取歌曲详细信息"""
    try:
        # 验证参数
        if source not in [0, 1]:
            raise HTTPException(
                status_code=400,
                detail="source参数必须是0(网易云)或1(QQ音乐)"
            )
        
        if not validate_song_id(song_id, source):
            raise HTTPException(
                status_code=400,
                detail="无效的歌曲ID格式"
            )
        
        # 获取对应的服务
        service = get_music_service(source)
        
        # 获取歌曲信息
        song_info = await service.get_song_info(song_id)
        
        if not song_info:
            raise HTTPException(
                status_code=404,
                detail="歌曲未找到"
            )
        
        return BaseResponse(
            code=200,
            message="success",
            data=song_info.dict()
        ).dict()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get song info error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取歌曲信息失败: {str(e)}"
        )