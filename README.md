# 辉夜 · 镜面练习室

跟着《我喜欢我自己》练动作。面对屏幕，画面左边跟自己的左边，右边跟右边。

**[进入练习室](https://windows114514pe.github.io/kaguya-mirror-studio/)　[直接练 C1 副歌](https://windows114514pe.github.io/kaguya-mirror-studio/#C1)　[保存单文件版](https://github.com/Windows114514PE/kaguya-mirror-studio/releases/latest/download/kaguya-studio.html)**

![镜面练习室起势](web/first.webp)

第一次练，点「副歌一」并选 0.5 倍，先只走脚。预副歌 B2 先勾左脚再勾右脚，进入 C1 后换成右、左。点「听讲解」可单听脚步、手位或神态。点「循环这句」会在当前句末回到开头。「更多」里可以放大脚步、看手腕脚踝、设 A/B 循环或逐帧检查。

| 想做什么 | 在哪里 |
| --- | --- |
| 把当前这句发给同伴 | 点「扫码」，复制带编号的链接。二维码指向练习室首页 |
| 查某个动作 | 在「选一句练」里输入编号或关键词，比如 C1、捂嘴 |
| 脱网练习 | 下载约 452 MB 的完整 HTML，保存到电脑后用 Chrome 或 Edge 打开即可 |
| 在手机上练 | 用手机浏览器打开在线版。进度存在该浏览器内 |
| 找演出文件 | 页面底部「排练与上台」可以预览或保存音乐、彩排、速记图和 62 页 PDF |

## 时间和素材

主段 03:25.25，拆成 44 句、330 个大拍。前后补段另有 10 句、80 拍，共 820 张半拍图。主视频 1280 × 720、60 帧，补段只有画面和教学提示。大拍间隔约 0.622 秒。手腕与脚踝标记经过姿态估计和人工对照，遮挡处会有偏差。

[原视频](https://www.youtube.com/watch?v=aLafw8LK3ok) 的 00:25 对应有声截段的起点。上台短版时长 01:02.30，长版 03:26.55，保留现场声。长版结尾接了同一录音较早的副歌尾音。分句和动作命名用于排练，原画、歌曲及编舞的权利归原权利人所有。

## 从源码构建

用 Python 3.10 或更新版本即可运行下列命令。在仓库根目录执行，网页构建和完整性检查只使用 Python 标准库。所有必要的发布媒体已随仓库提供。

```sh
python web/build.py --offline dist/kaguya-studio.html
python web/verify.py dist/kaguya-studio.html
python web/serve.py 8765
```

浏览器访问 `http://127.0.0.1:8765/`。也可直接双击 `dist/kaguya-studio.html`。网页单文件内嵌所有视频、配图、声音和舞谱，分块解码。练舞时不请求其他本地文件或远端服务，主动打开外部链接需要联网。

- `docs/` 是 GitHub Pages 静态站。媒体按需请求，主视频和讲解支持按时间跳转。
- `web/` 包含界面模板、交互代码、单文件打包、预览和验收脚本。`web/build.py` 读取 `work/` 的舞谱和音频索引、`docs/media/` 的已编码文件。
- `work/` 保存逐拍动作原稿、语音台本、口令、姿态数据、原分体版模板、制图、字幕、剪辑和测试脚本。`work/book.html` 与配套图片保留了舞谱排版源稿。
- 修改动作文字后可运行 `python work/data.py` 生成 `work/data.json`。语音、口令或拍点变化时还要相应更新素材与索引，再重建页面。
- 可选的浏览器测试需要 Playwright 和 Chromium。设置 `CHROME_PATH` 可指定本机 Chrome。运行 `python web/check_browser.py dist/kaguya-studio.html` 会以断网模式测试单文件。传入预览地址可测在线版。

原始制作流程依赖 FFmpeg、Windows 中文语音、字体、Python 图像及姿态工具，以及制作者自行提供的原始视频。`web/prepare_media.py` 用来从这些本地制作结果重新编码已发布的素材。常规网页打包可跳过这一步。原始录屏、第三方模型权重和临时处理缓存均未纳入仓库。

## 校验

v1.0.0 单文件 SHA-256

```text
5a9cf405229df182c2ec80c12e2c2489a86650b46416128d5dd6f9ff77ea3684  kaguya-studio.html
```
