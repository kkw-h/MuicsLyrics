# Music Lyrics API

高效稳定的音乐歌词获取API，支持网易云音乐和QQ音乐两大平台。

## 项目特性

- 🎵 **多平台支持**: 支持网易云音乐和QQ音乐
- 🔍 **智能搜索**: 支持歌曲名称模糊搜索
- 📝 **多格式歌词**: 支持LRC、SRT、TXT三种歌词格式
- 🌐 **翻译支持**: 支持歌词翻译显示
- ⚡ **高性能**: 基于FastAPI构建，支持异步处理
- 🛡️ **稳定可靠**: 完善的错误处理和重试机制
- 📚 **完整文档**: 自动生成的API文档
- 🔧 **易于部署**: 支持Docker容器化部署

## 快速开始

### 环境要求

- Python 3.8+
- pip

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置环境

复制环境变量示例文件并根据需要修改：

```bash
cp .env.example .env
```

### 启动服务

```bash
python run.py
```

或者直接运行：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后，访问以下地址：

- API文档: http://localhost:8000/docs
- ReDoc文档: http://localhost:8000/redoc
- 健康检查: http://localhost:8000/health

## API接口

### 基础信息

- **Base URL**: `http://localhost:8000/api/v1`
- **Content-Type**: `application/json`

### 接口列表

#### 1. 测试接口

```http
GET /api/v1/test
```

**响应示例**:
```json
{
  "code": 200,
  "message": "Hello World!",
  "data": {
    "status": "API is running"
  },
  "timestamp": 1640995200
}
```

#### 2. 获取支持的平台

```http
GET /api/v1/platforms
```

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "platforms": {
      "0": {
        "name": "netease",
        "display_name": "网易云音乐"
      },
      "1": {
        "name": "qq",
        "display_name": "QQ音乐"
      }
    }
  }
}
```

#### 3. 搜索歌曲

```http
GET /api/v1/search?name={歌曲名}&source={平台}&limit={数量}&offset={偏移}
```

**参数说明**:
- `name` (必需): 歌曲名称
- `source` (可选): 音乐平台，0=网易云音乐，1=QQ音乐，默认为1
- `limit` (可选): 返回数量限制，默认20，最大100
- `offset` (可选): 偏移量，默认0

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "songs": [
      {
        "id": "123456",
        "name": "青花瓷",
        "artist": "周杰伦",
        "album": "我很忙",
        "duration": 238,
        "platform": 1,
        "platform_name": "QQ音乐",
        "cover_url": "https://example.com/cover.jpg"
      }
    ],
    "total": 1,
    "limit": 20,
    "offset": 0,
    "platform": 1,
    "platform_name": "QQ音乐",
    "keyword": "青花瓷"
  }
}
```

#### 4. 获取歌词

```http
GET /api/v1/lyrics?id={歌曲ID}&source={平台}&format={格式}&include_translation={是否包含翻译}
```

**参数说明**:
- `id` (必需): 歌曲ID
- `source` (可选): 音乐平台，0=网易云音乐，1=QQ音乐，默认为1
- `format` (可选): 歌词格式，1=LRC，2=SRT，3=TXT，默认为1
- `include_translation` (可选): 是否包含翻译，默认为true

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "song_id": "123456",
    "song_name": "青花瓷",
    "artist": "周杰伦",
    "platform": 1,
    "platform_name": "QQ音乐",
    "has_lyric": true,
    "has_translation": false,
    "lyrics": [
      {
        "time": 0.0,
        "text": "素胚勾勒出青花笔锋浓转淡",
        "translation": null
      }
    ],
    "raw_lyric": "[00:00.00]素胚勾勒出青花笔锋浓转淡\\n",
    "translated_lyric": null
  }
}
```

#### 5. 获取歌曲信息

```http
GET /api/v1/song/{song_id}?source={平台}
```

**参数说明**:
- `song_id` (必需): 歌曲ID
- `source` (可选): 音乐平台，0=网易云音乐，1=QQ音乐，默认为1

### 兼容接口

为了兼容原有API，提供以下别名接口：

- `GET /api/v1/listSong` - 等同于 `/api/v1/search`
- `GET /api/v1/getLyric` - 等同于 `/api/v1/lyrics`

## 错误处理

API使用标准HTTP状态码，错误响应格式如下：

```json
{
  "code": 404,
  "message": "歌曲未找到",
  "data": {
    "song_id": "123456",
    "platform": 1
  },
  "timestamp": 1640995200
}
```

常见错误码：
- `400`: 请求参数错误
- `404`: 资源未找到
- `422`: 请求参数验证失败
- `500`: 服务器内部错误

## 项目结构

```
MuicsLyrics/
├── api/                    # API路由
│   ├── __init__.py
│   └── routes.py
├── services/               # 音乐服务
│   ├── __init__.py
│   ├── base.py
│   ├── netease.py
│   └── qq_music.py
├── logs/                   # 日志文件
├── config.py              # 配置文件
├── models.py              # 数据模型
├── utils.py               # 工具函数
├── main.py                # FastAPI应用
├── run.py                 # 启动脚本
├── requirements.txt       # 依赖列表
├── .env.example          # 环境变量示例
└── README.md             # 项目说明
```

## 开发说明

### 添加新的音乐平台

1. 在 `services/` 目录下创建新的服务类
2. 继承 `BaseMusicService` 基类
3. 实现必需的抽象方法
4. 在 `config.py` 中添加平台配置
5. 在路由中注册新服务

### 自定义配置

所有配置项都可以通过环境变量进行覆盖，参考 `.env.example` 文件。

## 许可证

MIT License

## 致谢

本项目参考了以下开源项目：
- [163MusicLyrics](https://github.com/jitwxs/163MusicLyrics) - 原始的C#版本
- [163MusicLyrics-webapi](https://github.com/dhjz/163MusicLyrics-webapi) - WebAPI版本