"""影记 VideoNotes 入口。

  python main.py                     启动桌面托盘（打包后即 exe 双击）
  python main.py --cli "视频链接"    命令行处理一次（便于调试/批量）
  python main.py --selftest          离线自测（不联网、不调 API）
  python main.py --demo [目录]       生成一份示例图文笔记，先看看效果
  python main.py --settings          直接打开设置窗口
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def main() -> int:
    args = sys.argv[1:]
    if "--selftest" in args:
        from tests.selftest import run
        return run()

    if "--demo" in args:
        from videonotes.demo import make_demo
        i = args.index("--demo")
        from pathlib import Path as _P
        target = _P(args[i + 1]) if i + 1 < len(args) and not args[i + 1].startswith("--") else None
        folder = make_demo(target)
        print(f"示例图文笔记已生成：{folder}")
        print("打开 summary.md 看精读笔记，brief.md 看极简要点，assets/ 是配图。")
        return 0

    from videonotes.config import Config
    from videonotes.pipeline import PipelineError, process

    if "--cli" in args:
        i = args.index("--cli")
        if i + 1 >= len(args):
            print("用法：python main.py --cli \"视频链接\" [--force]")
            return 2
        cfg = Config.load()
        if not cfg.output_dir:
            print("尚未设置输出文件夹，请先双击程序在「设置」里选好路径并保存。")
            return 2
        if not cfg.api_key:
            print("提示：未配置 API Key，将生成「字幕速览笔记」（非 AI 精读）。")
        try:
            r = process(args[i + 1], cfg, print, force="--force" in args)
            print("\n结果：", r.get("status"))
            print("文件夹：", r.get("folder"))
            return 0
        except PipelineError as e:
            print("失败：", e)
            return 1

    from videonotes.app import VideoNotesApp
    from videonotes.webui import WebUI
    app = VideoNotesApp()
    if "--settings" in args:
        app.web = WebUI(app).start()
        app.web.open("settings")
        print(f"设置页已打开：{app.web.url()}（按 Ctrl+C 结束）")
        import threading
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            return 0
    app.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
