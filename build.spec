# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 打包配置：产出单个 exe，内含 yt-dlp + ffmpeg，朋友无需装任何环境。"""
from PyInstaller.utils.hooks import collect_all
import imageio_ffmpeg

datas, binaries, hiddenimports = [], [], []

# 可选本地语音转写（无平台字幕时自动启用）：faster-whisper 全家桶
_ASR_OK = True
try:
    import faster_whisper  # noqa: F401
except ImportError:
    _ASR_OK = False

if _ASR_OK:
    for pkg in ("faster_whisper", "ctranslate2", "onnxruntime", "tokenizers",
                "huggingface_hub", "numpy", "av"):
        try:
            d, b, h = collect_all(pkg)
            datas += d
            binaries += b
            hiddenimports += h
        except Exception as e:
            print("WARN collect_all(%s): %s" % (pkg, e))

for pkg in ("yt_dlp", "imageio_ffmpeg"):
    d, b, h = collect_all(pkg)
    datas += d
    binaries += b
    hiddenimports += h

# 确保 ffmpeg 可执行文件本体被带上（imageio-ffmpeg 的二进制是程序包数据）
ff = imageio_ffmpeg.get_ffmpeg_exe()
if ff and not any(ff in x[0] for x in binaries):
    binaries.append((ff, "imageio_ffmpeg/binaries"))

hiddenimports += [
    "pystray._win32",
    "PIL.Image", "PIL.ImageDraw",
    "http.server", "webbrowser", "secrets", "tests.selftest",
    "videonotes.app", "videonotes.config", "videonotes.demo",
    "videonotes.fetcher", "videonotes.frames", "videonotes.native_dialogs",
    "videonotes.pipeline", "videonotes.providers", "videonotes.summarizer",
    "videonotes.transcript", "videonotes.webui", "videonotes.writer",
]

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "matplotlib"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="VideoNotes",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # 托盘程序，不要黑框
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="assets/icon.ico",
)
