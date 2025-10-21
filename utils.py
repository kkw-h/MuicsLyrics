"""
工具函数模块
"""
import re
import json
import time
import hashlib
import base64
from typing import Dict, List, Optional, Any
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import random
import string


def generate_random_string(length: int = 16) -> str:
    """生成随机字符串"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def md5_hash(text: str) -> str:
    """MD5哈希"""
    return hashlib.md5(text.encode('utf-8')).hexdigest()


def aes_encrypt(text: str, key: str, iv: str = None) -> str:
    """AES加密"""
    if iv is None:
        iv = "0102030405060708"
    
    key = key.encode('utf-8')
    iv = iv.encode('utf-8')
    text = text.encode('utf-8')
    
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_text = pad(text, AES.block_size)
    encrypted = cipher.encrypt(padded_text)
    
    return base64.b64encode(encrypted).decode('utf-8')


def netease_encrypt_params(params: Dict[str, Any]) -> Dict[str, str]:
    """网易云音乐参数加密"""
    # 网易云音乐的加密参数
    modulus = "00e0b509f6259df8642dbc35662901477df22677ec152b5ff68ace615bb7b725152b3ab17a876aea8a5aa76d2e417629ec4ee341f56135fccf695280104e0312ecbda92557c93870114af6c9d05c4f7f0c3685b7a46bee255932575cce10b424d813cfe4875d3e82047b97ddef52741d546b8e289dc6935b3ece0462db0a22b8e7"
    nonce = "0CoJUm6Qyw8W8jud"
    pub_key = "010001"
    
    # 生成随机16位字符串
    sec_key = generate_random_string(16)
    
    # 第一次加密
    enc_text = aes_encrypt(json.dumps(params), nonce)
    # 第二次加密
    enc_text = aes_encrypt(enc_text, sec_key)
    
    # RSA加密secKey (网易云音乐特殊RSA加密)
    enc_sec_key = rsa_encrypt(sec_key, pub_key, modulus)
    
    return {
        "params": enc_text,
        "encSecKey": enc_sec_key
    }


def rsa_encrypt(text: str, pub_key: str, modulus: str) -> str:
    """网易云音乐特殊RSA加密"""
    # 反转字符串
    text = text[::-1]
    
    # 转换为十六进制
    hex_text = text.encode('utf-8').hex()
    
    # 转换为大整数
    text_int = int(hex_text, 16)
    pub_key_int = int(pub_key, 16)
    modulus_int = int(modulus, 16)
    
    # RSA加密: (text^pub_key) % modulus
    encrypted_int = pow(text_int, pub_key_int, modulus_int)
    
    # 转换为十六进制字符串，并补齐到256位
    encrypted_hex = hex(encrypted_int)[2:]  # 去掉'0x'前缀
    return encrypted_hex.zfill(256)  # 补齐到256位


def qq_music_sign(params: Dict[str, Any]) -> str:
    """QQ音乐签名生成"""
    # QQ音乐签名算法 (简化版本)
    sorted_params = sorted(params.items())
    query_string = "&".join([f"{k}={v}" for k, v in sorted_params])
    return md5_hash(query_string + "NVPh5oo715z5DIWAeQlhMDsWXXQV4hwt")


def parse_lrc_time(time_str: str) -> float:
    """解析LRC时间格式 [mm:ss.xx] 为秒数"""
    if not time_str:
        return 0.0
    
    # 移除方括号
    time_str = time_str.strip('[]')
    
    try:
        # 分割分钟和秒
        parts = time_str.split(':')
        if len(parts) != 2:
            return 0.0
        
        minutes = int(parts[0])
        seconds = float(parts[1])
        
        return minutes * 60 + seconds
    except (ValueError, IndexError):
        return 0.0


def format_time_to_lrc(seconds: float) -> str:
    """将秒数格式化为LRC时间格式"""
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"[{minutes:02d}:{secs:05.2f}]"


def parse_lrc_lyrics(lrc_text: str) -> List[Dict[str, Any]]:
    """解析LRC歌词文本"""
    if not lrc_text:
        return []
    
    lyrics = []
    lines = lrc_text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 匹配时间标签
        time_pattern = r'\[(\d{2}:\d{2}\.\d{2})\]'
        matches = re.findall(time_pattern, line)
        
        if matches:
            # 提取歌词文本
            text = re.sub(time_pattern, '', line).strip()
            
            # 为每个时间标签创建歌词行
            for time_str in matches:
                time_seconds = parse_lrc_time(f"[{time_str}]")
                lyrics.append({
                    "time": time_seconds,
                    "text": text
                })
    
    # 按时间排序
    lyrics.sort(key=lambda x: x["time"])
    return lyrics


def format_lyrics_to_lrc(lyrics: List[Dict[str, Any]]) -> str:
    """将歌词列表格式化为LRC格式"""
    lrc_lines = []
    
    for lyric in lyrics:
        time_str = format_time_to_lrc(lyric.get("time", 0.0))
        text = lyric.get("text", "")
        lrc_lines.append(f"{time_str}{text}")
    
    return '\n'.join(lrc_lines)


def format_lyrics_to_srt(lyrics: List[Dict[str, Any]]) -> str:
    """将歌词列表格式化为SRT格式"""
    srt_lines = []
    
    for i, lyric in enumerate(lyrics):
        start_time = lyric.get("time", 0.0)
        # 假设每行歌词持续3秒
        end_time = start_time + 3.0
        
        # 下一行的开始时间作为结束时间
        if i + 1 < len(lyrics):
            next_time = lyrics[i + 1].get("time", 0.0)
            if next_time > start_time:
                end_time = next_time
        
        # 格式化时间
        start_str = format_srt_time(start_time)
        end_str = format_srt_time(end_time)
        
        text = lyric.get("text", "")
        
        srt_lines.extend([
            str(i + 1),
            f"{start_str} --> {end_str}",
            text,
            ""
        ])
    
    return '\n'.join(srt_lines)


def format_srt_time(seconds: float) -> str:
    """格式化SRT时间格式 HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds % 1) * 1000)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def clean_text(text: str) -> str:
    """清理文本，移除特殊字符"""
    if not text:
        return ""
    
    # 移除HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    # 移除多余空白
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def validate_song_id(song_id: str, platform: int) -> bool:
    """验证歌曲ID格式"""
    if not song_id:
        return False
    
    if platform == 0:  # 网易云音乐
        return song_id.isdigit() and len(song_id) <= 20
    elif platform == 1:  # QQ音乐
        return bool(re.match(r'^[a-zA-Z0-9]+$', song_id)) and len(song_id) <= 50
    
    return False


def get_current_timestamp() -> int:
    """获取当前时间戳"""
    return int(time.time())


def format_duration(seconds: int) -> str:
    """格式化时长为 MM:SS 格式"""
    if not seconds:
        return "00:00"
    
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"