# 日常整理、本地音视频与无噪音阅读工具箱（Automation & Daily）

> 适用对象：AI Agent 编排参考 / 隐私优先的日常效率与信息获取
> 最后核验：`2026-12-25`（基于官方一手仓库与 2026 公开文档核验）

## 一、本地离线音视频转文字（录音不出电脑）

### 1. Buzz（零门槛跨平台离线转写桌面软件）
- **官方链接**：`https://github.com/chidiwilliams/buzz`（文档：`https://chidiwilliams.github.io/buzz/docs`）
- **适用场景**：普通人把会议录音、访谈、课程音频在自己电脑上完全离线转成 TXT / SRT / VTT 字幕，支持说话人区分、文件夹自动监控，内置 Whisper、Faster Whisper、Qwen3-ASR、FunASR 等多种模型。
- **费用与隐私**：完全免费开源（MIT 协议），默认 **100% 本地离线运行**（支持 macOS、Windows、Linux）。
- **何时不要用**：老款 Intel 芯片 Mac（v1.4.5 起仅支持 Apple Silicon）；实时麦克风转写较吃性能，更适合录完后离线批量转写。
- **AI Agent 提醒**：Windows 安装包未做商业代码签名，可能触发 SmartScreen 提示，务必提醒用户只从官方 GitHub Releases 下载；软件内可选的“AI 翻译/摘要 API”会把文字发往第三方接口，涉密录音不要开启该选项。
- **核验状态**：一手源核验（2026-12-25）。

### 2. whisper.cpp（极速命令行离线语音引擎）
- **官方链接**：`https://github.com/ggml-org/whisper.cpp`
- **适用场景**：让 AI Agent 或自动化脚本在本地批量、高速转写音频，对 Apple Silicon（Metal/Core ML）、NVIDIA CUDA 与普通 CPU 均有极佳优化。
- **费用与隐私**：完全免费开源（MIT 协议），模型下载后 **100% 离线运行**。
- **何时不要用**：只想鼠标拖拽点一下的零基础用户（优先选 Buzz 或 MacWhisper）。
- **AI Agent 提醒**：`whisper-cli` 原生要求 16-bit WAV 输入，编排工作流时需先用 `ffmpeg` 转码；大模型约需 3.9 GB 内存，按用户设备选择 `small`（约 852 MB）或 `medium`（约 2.1 GB）。
- **核验状态**：一手源核验（2026-12-25）。

### 3. MacWhisper（macOS 拖拽式极简转写）
- **适用场景**：Mac 用户希望获得最省心的原生拖拽体验，快速整理播客、会议和采访。
- **费用与隐私**：本地运行（底层基于 whisper.cpp/CoreML）；免费版支持 Tiny/Base 模型，Pro 买断约 €59（学生/记者/非营利有 25% 折扣）。
- **何时不要用**：Windows/Linux 用户，或坚持必须使用开源可审计软件的场景（软件本体闭源）。
- **AI Agent 提醒**：不要为涉密录音开启软件内置的付费云端 Assistant 附加功能。
- **核验状态**：2026 公开对比核验（2026-12-25）。

---

## 二、局域网安全传文件

### 4. LocalSend（跨平台离线版 AirDrop）
- **官方链接**：`https://github.com/localsend/localsend`
- **适用场景**：在手机（Android/iOS）与电脑（macOS/Windows/Linux）之间通过同一局域网高速互传照片、文档和文字，**完全不经过任何云端服务器，也无需互联网**。
- **费用与隐私**：完全免费开源（Apache-2.0），局域网内采用 HTTPS + 临时 TLS 证书加密传输。
- **何时不要用**：两台设备不在同一个 Wi-Fi/局域网，或所在公共 Wi-Fi 开启了 AP 隔离无法互通时。
- **AI Agent 提醒**：需要防火墙放行 TCP/UDP `53317` 端口及系统“本地网络”权限；软件不带自动更新，建议通过官方应用商店或 Homebrew/Winget 安装；在公共 Wi-Fi 下**切勿**为求提速而关闭加密选项。
- **核验状态**：一手源核验（2026-12-25）。

---

## 三、本地媒体归档与无算法噪音阅读

### 5. yt-dlp（本地音视频与字幕归档）
- **官方链接**：`https://github.com/yt-dlp/yt-dlp`
- **适用场景**：保存公开讲座、教学视频或提取字幕供学习与 AI 总结，支持数千个视频站点。
- **费用与隐私**：完全免费开源（Unlicense / 独立二进制为 GPLv3+），本地直接连接目标站点，不经第三方在线解析站（避开满屏广告和钓鱼下载按钮）。
- **何时不要用**：完全不愿接触命令行的用户（需配合 AI Agent 生成命令运行，且通常依赖 `ffmpeg`）。
- **AI Agent 提醒（安全红线）**：(1) 仅从官方仓库更新，切勿使用 `--update-to` 指向陌生第三方分支；(2) `--cookies-from-browser` 会读取浏览器登录凭证，属于高敏感权限，非必要不建议新手使用；(3) 尊重版权，仅用于合法的个人学习与公开资料归档。
- **核验状态**：一手源核验（2026-12-25）。

### 6. Miniflux 与 FreshRSS（无算法噪音的 RSS 订阅阅读）
- **Miniflux**：极简开源 RSS 阅读器（Apache 2.0），支持自托管（需 PostgreSQL）或官方托管（$15/年）。主打隐私友好——自动抓取全文并**剥离追踪参数与隐形统计像素**，非常适合搭配 AI 定期汇总高质量信息源。
- **FreshRSS**（官方扩展库：`https://github.com/FreshRSS/Extensions/`）：免费自托管 RSS 阅读器，界面更丰富，适合喜欢在网页端分类管理订阅源的用户。
- **AI Agent 提醒**：在 FreshRSS 中只启用官方审核过的扩展，**切勿开启**明确标注为不安全的 `Unsafe Autologin`，且注意部分可选 AI 分类扩展会将文章发送至外部 API。
- **核验状态**：2026 公开文档核验（2026-12-25）。
