#!/usr/bin/env python3
"""
API测试脚本
"""
import asyncio
import httpx
import json
from typing import Dict, Any


class APITester:
    """API测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api/v1"
    
    async def test_health(self) -> Dict[str, Any]:
        """测试健康检查接口"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/health")
            return {
                "endpoint": "/health",
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text
            }
    
    async def test_root(self) -> Dict[str, Any]:
        """测试根接口"""
        async with httpx.AsyncClient() as client:
            response = await client.get(self.base_url)
            return {
                "endpoint": "/",
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text
            }
    
    async def test_api_test(self) -> Dict[str, Any]:
        """测试API测试接口"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.api_base}/test")
            return {
                "endpoint": "/api/v1/test",
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text
            }
    
    async def test_platforms(self) -> Dict[str, Any]:
        """测试平台列表接口"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.api_base}/platforms")
            return {
                "endpoint": "/api/v1/platforms",
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text
            }
    
    async def test_search(self, name: str = "青花瓷", source: int = 1) -> Dict[str, Any]:
        """测试搜索接口"""
        params = {"name": name, "source": source, "limit": 5}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{self.api_base}/search", params=params)
            return {
                "endpoint": "/api/v1/search",
                "params": params,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text
            }
    
    async def test_lyrics(self, song_id: str, source: int = 1) -> Dict[str, Any]:
        """测试歌词获取接口"""
        params = {"id": song_id, "source": source, "format": 1}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{self.api_base}/lyrics", params=params)
            return {
                "endpoint": "/api/v1/lyrics",
                "params": params,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text
            }
    
    async def test_song_info(self, song_id: str, source: int = 1) -> Dict[str, Any]:
        """测试歌曲信息接口"""
        params = {"source": source}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{self.api_base}/song/{song_id}", params=params)
            return {
                "endpoint": f"/api/v1/song/{song_id}",
                "params": params,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text
            }
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始API测试...")
        print("=" * 60)
        
        # 基础接口测试
        tests = [
            ("健康检查", self.test_health()),
            ("根接口", self.test_root()),
            ("API测试", self.test_api_test()),
            ("平台列表", self.test_platforms()),
        ]
        
        for test_name, test_coro in tests:
            try:
                result = await test_coro
                print(f"✅ {test_name}: {result['status_code']}")
                if result['status_code'] != 200:
                    print(f"   错误: {result['response']}")
            except Exception as e:
                print(f"❌ {test_name}: 异常 - {str(e)}")
        
        print("\n" + "=" * 60)
        
        # 搜索测试
        print("🔍 测试搜索功能...")
        try:
            search_result = await self.test_search()
            print(f"✅ 搜索测试: {search_result['status_code']}")
            
            if search_result['status_code'] == 200:
                response_data = search_result['response']
                if response_data.get('data', {}).get('songs'):
                    songs = response_data['data']['songs']
                    print(f"   找到 {len(songs)} 首歌曲")
                    
                    # 测试第一首歌的歌词获取
                    if songs:
                        first_song = songs[0]
                        song_id = first_song['id']
                        source = first_song['platform']
                        
                        print(f"\n🎵 测试歌词获取: {first_song['name']} - {first_song['artist']}")
                        
                        # 测试歌词获取
                        lyrics_result = await self.test_lyrics(song_id, source)
                        print(f"✅ 歌词获取: {lyrics_result['status_code']}")
                        
                        if lyrics_result['status_code'] == 200:
                            lyrics_data = lyrics_result['response']['data']
                            print(f"   歌词状态: {'有歌词' if lyrics_data.get('has_lyric') else '无歌词'}")
                            print(f"   翻译状态: {'有翻译' if lyrics_data.get('has_translation') else '无翻译'}")
                        
                        # 测试歌曲信息获取
                        song_info_result = await self.test_song_info(song_id, source)
                        print(f"✅ 歌曲信息: {song_info_result['status_code']}")
                else:
                    print("   未找到歌曲")
            else:
                print(f"   搜索失败: {search_result['response']}")
                
        except Exception as e:
            print(f"❌ 搜索测试异常: {str(e)}")
        
        print("\n" + "=" * 60)
        print("🎉 测试完成!")


async def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Music Lyrics API 测试工具")
    parser.add_argument("--url", default="http://localhost:8000", help="API服务地址")
    parser.add_argument("--song", default="青花瓷", help="测试歌曲名称")
    
    args = parser.parse_args()
    
    tester = APITester(args.url)
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())