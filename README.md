# 影记 VideoNotes

> 把一个视频链接，变成一份能复习的图文笔记。

复制视频链接 → 右键托盘图标 → 等通知 → 打开文件夹。一个 **Windows 单文件桌面小工具**，双击即用，不用装 Python、ffmpeg 或任何环境。

- **当前版本**：0.1.0
- **平台**：Windows（用了系统托盘、DPAPI 加密与 `os.startfile`）
- **下载**：到本仓库的 **Releases** 页取 `VideoNotes.exe` 或 `VideoNotes-分享包.zip`
- **本地网页设置界面**：只监听 `127.0.0.1` 随机端口、URL 带一次性 token，不对外暴露

## 它生成什么

每个视频一个独立文件夹，图片全部用**相对路径**引用，整个文件夹可以随便搬走、压缩发给别人，也能被 Obsidian / Notion / Typora 直接识别。

| 文件 | 内容 |
| --- | --- |
| `summary.md` | 中文精读笔记：章节、可点击时间戳、关键帧配图、金句、核心术语表、折叠式自测题 |
| `brief.md` | 极简要点 + 章节速查表 |
| `assets/` | 按时间戳截取的关键帧，保留源视频原始清晰度并自动去重 |
| `transcript.srt` | 带时间戳的完整转写稿 |
| `meta.json` | 来源、模型通道、转写来源与截图参数 |

时间戳可点击跳回原视频对应秒数（B 站 / YouTube）。

## 实际效果

下图来自一次真实生成（AI Agent 课程 P5「上下文与上下文窗口」），关键帧为 **1866×1080 原始像素**：

![关键帧：上下文、请求与会话](docs/preview/frame_000019.jpg)

![关键帧：系统提示词与工具定义](docs/preview/frame_000159.jpg)

## 使用（拿到 exe 的人看这里）

1. 双击 `VideoNotes.exe`，托盘出现小图标，首次运行自动打开设置页。
2. 设置页里选「输出文件夹」，再选模型通道并填**自己的** API Key →「测试连接」→「保存设置」。推荐「硅基流动（有免费额度）」；Key 用 Windows DPAPI 加密存在本机，只有当前 Windows 用户能解开。
3. 复制视频链接（B 站 / YouTube / 抖音，分享文案、纯 BV 号也能识别）→ 右键托盘 →「总结剪贴板里的视频链接」。

不填 Key 也能用，会生成「字幕速览笔记」（按时间切片整理的字幕原文摘录 + 关键帧），但不是 AI 精读；填好 Key 后重新总结同一视频即可升级。想先看成品，可在设置页点「生成示例笔记」，不联网也能出一份样例。

完整说明见 [使用说明](使用说明.md)；托盘菜单里的「❓ 使用帮助」也有同样内容。

## 从源码运行与打包

```bash
python -m pip install -r requirements.txt
python main.py --selftest     # 离线回归自测，不联网、不调 API
python main.py --demo         # 生成一份示例图文笔记
python main.py --cli "视频链接"
python build.py               # 产出 dist/VideoNotes.exe
```

`build.spec` 会把 yt-dlp、ffmpeg、faster-whisper 全家桶、Pillow、pystray 全部打进单个 exe，所以使用者无需任何环境。

## 分发与校验

**exe 不要 commit 进仓库**：GitHub 对超过 50 MiB 的文件给出警告，超过 100 MiB 直接拒绝。程序本体通过 **Releases** 分发，发布说明模板见 [RELEASE_TEMPLATE.md](RELEASE_TEMPLATE.md)。

| 文件 | 大小 | SHA-256 |
| --- | --- | --- |
| `VideoNotes.exe` | 165,704,452 字节 | `4bcdb8a345e0d059f363112a3cfc0ec70a3b1b0c97deef638aadc0cc75d29bf8` |
| `VideoNotes-分享包.zip` | 165,103,576 字节 | `0179dd4fd2a49862241078a418c0b978ef69a23064dc9f2f48cf619880adc05e` |

分享包 zip 内含 exe、使用说明、介绍页、SHA256.txt 与两张效果预览图。校验一致说明文件在传输过程中没损坏、也没被替换。

## 关键实现

- **截图清晰度**：视频源优先 1080P，PNG 保留原始像素（不再默认缩成 960px）；在证据时间点附近选更清晰稳定帧。
- **配图有效性**：黄色字幕感知 + 精确感知哈希去重，不为每章硬塞同一张幻灯片；`evidence` 强制落在对应章节内。
- **转写**：优先平台字幕，没有时在本机用 faster-whisper 转写（默认 `medium`、`beam_size=5`），首次需联网下载一次模型。
- **总结**：区分作者观点与普遍规律，离题闲谈单列「延伸」，不猜不确定的专名。
- **配置**：`%APPDATA%/VideoNotes/config.json`；API Key 在 Windows 上用 DPAPI 加密，非 Windows 降级为弱混淆并明确标注。
- **通道预设**：DeepSeek、硅基流动、Kimi、Gemini、OpenAI 及自定义 OpenAI 兼容端点。WorkBuddy 客户端积分目前没有供第三方程序调用的 API，不能直接用在这里。

## 使用边界

仅建议用于**个人学习研究**，请勿分发原视频或全片字幕。笔记由 AI 依据机器转写稿整理，专名、型号、引用和数据建议回源核对 —— `summary.md` 末尾也附有这条提示。

## 反馈

欢迎提 issue 或 PR。报告问题时附上：视频平台与链接类型、设置页里的通道与模型、托盘「📋 任务与日志」中的报错片段（注意**不要粘贴 API Key**）。
