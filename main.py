import os
import io
import zlib
import shutil
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, UploadFile, Form, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from PIL import Image, ImageSequence

# 检查依赖
try:
    import svga_pb2
except ImportError:
    print("【错误】找不到 svga_pb2 模块，请确保 svga_pb2.py 在当前目录下。")
    svga_pb2 = None

app = FastAPI()


# --------------------------------------------------------------------------
# 核心转换逻辑
# --------------------------------------------------------------------------
def compress_frame(image):
    if image.mode == 'P':
        return image
    return image.convert("RGBA").quantize(colors=256, method=2)


def process_gif_to_svga_bytes(gif_bytes: bytes, max_frames_limit: int = 0, use_webp: bool = True) -> bytes:
    if not svga_pb2:
        raise ImportError("Missing svga_pb2")

    im = Image.open(io.BytesIO(gif_bytes))
    org_width, org_height = im.size

    # 获取 FPS
    try:
        duration = im.info.get('duration', 100)
        org_fps = 1000 // duration if duration > 0 else 20
    except:
        org_fps = 20

    # 提取所有帧
    all_frames = [frame.copy() for frame in ImageSequence.Iterator(im)]
    total_org_frames = len(all_frames)

    frames_to_process = all_frames
    final_fps = org_fps

    # --- 处理最大帧数限制逻辑 ---
    if max_frames_limit > 0 and total_org_frames > max_frames_limit:
        step = total_org_frames / max_frames_limit
        indices = [int(i * step) for i in range(max_frames_limit)]
        indices = [min(i, total_org_frames - 1) for i in indices]
        frames_to_process = [all_frames[i] for i in indices]

        # 重新计算 FPS 以保持动画总时长不变
        original_duration_sec = total_org_frames / org_fps
        final_fps = int(len(frames_to_process) / original_duration_sec) if original_duration_sec > 0 else org_fps
        if final_fps < 1: final_fps = 1

    # --- 构建 SVGA Protobuf 对象 ---
    movie = svga_pb2.MovieEntity()
    movie.version = "2.0"
    movie.params.viewBoxWidth = float(org_width)
    movie.params.viewBoxHeight = float(org_height)
    movie.params.fps = final_fps
    movie.params.frames = len(frames_to_process)

    for i, frame in enumerate(frames_to_process):
        # 创建透明画布，防止帧叠加残留
        temp_canvas = Image.new("RGBA", (org_width, org_height))
        frame_rgba = frame.convert("RGBA")
        temp_canvas.paste(frame_rgba, (0, 0), frame_rgba)

        img_byte_arr = io.BytesIO()

        # ========================================================
        # 【核心修复】：定义文件后缀名变量
        # ========================================================
        file_ext = ".png"  # 默认后缀

        if use_webp:
            # WebP 模式
            # 建议使用 lossless=True 保证像素材质，或者 quality=80~90
            temp_canvas.save(img_byte_arr, format='WEBP', quality=80, method=6)
            file_ext = ".webp"  # <--- 关键：标记后缀
        else:
            # PNG 模式
            try:
                compressed_img = compress_frame(temp_canvas)
            except:
                compressed_img = temp_canvas
            compressed_img.save(img_byte_arr, format='PNG', optimize=True)
            file_ext = ".png"  # <--- 关键：标记后缀

        # ========================================================
        # 【核心修复】：在 key 中拼接后缀名
        # 播放器(Player)会根据 key 的后缀 (.webp/.png) 来决定如何解码图片数据
        # ========================================================
        key = f"img_{i}{file_ext}"

        movie.images[key] = img_byte_arr.getvalue()

        # 添加 Sprite
        sprite = movie.sprites.add()
        sprite.imageKey = key  # 这里引用的 key 必须带后缀

        # 设置每一帧的属性 (Frame Entity)
        for frame_index in range(len(frames_to_process)):
            f_entity = sprite.frames.add()

            # 标准矩阵 (无缩放位移)
            f_entity.transform.a = 1.0
            f_entity.transform.d = 1.0
            f_entity.transform.b = 0.0
            f_entity.transform.c = 0.0
            f_entity.transform.tx = 0.0
            f_entity.transform.ty = 0.0

            # 布局尺寸
            f_entity.layout.width = float(org_width)
            f_entity.layout.height = float(org_height)
            f_entity.layout.x = 0.0
            f_entity.layout.y = 0.0

            # 控制可见性：只在当前帧 index 显示，其他帧透明度设为 0
            f_entity.alpha = 1.0 if frame_index == i else 0.0

    # 压缩并返回二进制
    return zlib.compress(movie.SerializeToString(), level=9)


# --------------------------------------------------------------------------
# API 路由
# --------------------------------------------------------------------------

@app.post("/api/convert")
async def convert_gif(
        file: UploadFile = File(...),
        max_frames_limit: str = Form(default=""),
        use_webp: str = Form(default="true"),
        session_id: str = Form(...)
):
    try:
        # 1. 解析参数
        limit = int(max_frames_limit) if max_frames_limit and max_frames_limit.isdigit() else 0
        is_webp = use_webp.lower() == 'true'

        # 2. 读取文件并转换
        file_content = await file.read()
        svga_bytes = process_gif_to_svga_bytes(file_content, limit, is_webp)

        # 3. 文件保存逻辑
        date_str = datetime.now().strftime("%Y-%m-%d")
        file_name = Path(file.filename).with_suffix('.svga').name

        save_dir = Path("downloads") / date_str / session_id
        save_dir.mkdir(parents=True, exist_ok=True)

        save_path = save_dir / file_name

        with open(save_path, "wb") as f:
            f.write(svga_bytes)

        print(f"✅ 文件已归档 ({'WebP' if is_webp else 'PNG'}): {save_path}")

        # 4. 返回流给前端直接下载/预览
        return StreamingResponse(
            io.BytesIO(svga_bytes),
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f"attachment; filename={file_name}",
                "X-Saved-Path": str(save_path)
            }
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


# --------------------------------------------------------------------------
# 挂载静态文件
# --------------------------------------------------------------------------
if os.path.exists("static"):
    app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn

    print(f"🚀 服务已启动: http://127.0.0.1:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)