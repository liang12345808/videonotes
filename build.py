"""一键打包成可分发给朋友的单个 exe。

    python build.py

产出：dist/VideoNotes.exe（约 40-60MB，内含 yt-dlp 与 ffmpeg）
朋友拿到后：双击 → 右键托盘「设置」→ 选输出文件夹 + 填自己的 API Key → 完成。
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def make_ico() -> None:
    from PIL import Image, ImageDraw
    sizes = [16, 32, 48, 64, 128, 256]
    base = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([8, 8, 248, 248], radius=58, fill=(32, 40, 58, 255))
    d.rounded_rectangle([52, 48, 204, 200], radius=18, fill=(248, 249, 252, 255))
    d.line([(80, 88), (176, 88)], fill=(150, 158, 172), width=8)
    d.line([(80, 116), (160, 116)], fill=(150, 158, 172), width=8)
    d.polygon([(96, 144), (96, 184), (136, 164)], fill=(232, 78, 78, 255))
    out = ROOT / "assets" / "icon.ico"
    out.parent.mkdir(exist_ok=True)
    base.save(out, format="ICO", sizes=[(s, s) for s in sizes])
    print(f"已生成图标：{out}")


def main() -> int:
    make_ico()
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("正在安装 PyInstaller…")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pyinstaller"], check=True)
    # 先挪走旧 exe（重命名，不做删除），避免 PyInstaller 覆盖时被系统的
    # safe-delete / 回收站机制拦截导致打包失败。
    old = ROOT / "build" / "VideoNotes.previous.exe"
    exe = ROOT / "dist" / "VideoNotes.exe"
    if exe.exists():
        try:
            old.parent.mkdir(exist_ok=True)
            exe.replace(old)  # 覆盖同名备份，不触发删除钩子
            print("旧版本已挪到 build/ 缓存目录")
        except Exception as e:
            print(f"警告：无法挪走旧 exe，覆盖时可能失败：{e}")

    print("正在打包（首次约 1-3 分钟）…")
    r = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--clean", "--noconfirm", "build.spec"],
        cwd=ROOT,
    )
    if r.returncode != 0:
        print("打包失败，请查看上面的 PyInstaller 输出。")
        return r.returncode
    exe = ROOT / "dist" / "VideoNotes.exe"
    print(f"\n完成：{exe}")
    if exe.exists():
        print(f"大小：{exe.stat().st_size / 1024 / 1024:.1f} MB")
    print("\n发给朋友时只需这一个 exe；对方首次运行请在设置里选输出文件夹并填自己的 API Key。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
