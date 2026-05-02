# GIF 转 SVGA 转换器

中文文档 | [English](README.md)

一个现代化的 Web 应用，用于将 GIF 动画转换为 SVGA 格式，支持实时预览。

## 功能特性

- 🎬 GIF 转 SVGA 格式转换
- 🖼️ 支持 WebP 和 PNG 图片格式
- 📊 可调节帧数限制
- 👁️ SVGA 实时预览
- 📱 响应式设计，支持移动端
- 🐳 支持 Docker 容器化部署

## 技术栈

- **后端**: FastAPI (Python 3.12)
- **前端**: Vue 3 + Tailwind CSS
- **图像处理**: Pillow
- **协议缓冲区**: protobuf (SVGA 格式)

## 快速开始

### 使用 Docker（推荐）

```bash
# 构建镜像
docker build -t gif2svga .

# 运行容器
docker run -d -p 8000:8000 gif2svga
```

访问 http://localhost:8000 即可使用

### 本地开发

1. 克隆仓库：
```bash
git clone https://github.com/ikyxxs/gif2svga.git
cd gif2svga
```

2. 创建虚拟环境并安装依赖：
```bash
python -m venv venv
source venv/bin/activate  # Windows 使用: venv\Scripts\activate
pip install -r requirements.txt
```

3. 运行应用：
```bash
python main.py
```

服务将在 http://127.0.0.1:8000 启动

## API 接口

### POST /api/convert

将 GIF 文件转换为 SVGA 格式。

**参数：**
- `file`: GIF 文件（必填）
- `session_id`: 会话标识符（必填）
- `max_frames_limit`: 最大帧数限制（可选，默认：0 = 不限制）
- `use_webp`: 使用 WebP 格式（可选，默认：true）

**响应：**
- Content-Type: `application/octet-stream`
- SVGA 二进制文件

**示例：**
```bash
curl -X POST "http://localhost:8000/api/convert" \
  -F "file=@animation.gif" \
  -F "session_id=test123" \
  -F "max_frames_limit=30" \
  -F "use_webp=true" \
  --output output.svga
```

## 项目结构

```
gif2svga/
├── main.py              # FastAPI 应用和转换逻辑
├── svga.proto           # SVGA 协议缓冲区定义
├── svga_pb2.py          # 生成的 protobuf Python 代码
├── requirements.txt     # Python 依赖
├── Dockerfile           # Docker 配置
├── .dockerignore        # Docker 构建排除项
├── .gitignore          # Git 排除项
├── static/
│   └── index.html       # 前端 Web 界面
└── downloads/           # 生成的 SVGA 文件（运行时创建）
```

## 配置说明

应用默认运行在 8000 端口。你可以在 `main.py` 中修改端口：

```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

## SVGA 格式说明

SVGA 是一种用于移动应用的轻量级动画格式。本转换器支持：
- SVGA 2.0 版本格式
- PNG 和 WebP 图片压缩
- 帧率保持
- 透明背景支持

## 浏览器支持

Web 界面支持所有现代浏览器：
- Chrome/Edge（推荐）
- Firefox
- Safari
- 移动端浏览器

## 开发指南

### 环境要求
- Python 3.12+
- Docker（可选）

### 从源码构建

如果你修改了 `svga.proto`，需要重新生成 Python 代码：

```bash
protoc --python_out=. svga.proto
```

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 贡献指南

欢迎贡献代码！请随时提交 Pull Request。

## 致谢

- [SVGA](https://github.com/svga/SVGA-Spec) - SVGA 格式规范
- [FastAPI](https://fastapi.tiangolo.com/) - 现代 Python Web 框架
- [Pillow](https://python-pillow.org/) - Python 图像处理库
