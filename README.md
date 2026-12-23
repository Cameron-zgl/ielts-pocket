# IELTS Pocket

静态雅思阅读 PWA。GitHub Pages 选择从 `main` 的 `/ (root)` 发布。用 iPhone Safari 打开站点，分享 → 添加到主屏幕，首次联网打开桌面应用，首页底部显示缓存成功后可以离线复习。收藏和打卡不上传、不跨设备同步。朗读使用系统语音，可用性取决于设备。

更新：Day 1–2 使用已有的 Markdown；其余短课编辑 `weekdays.json`，长练与最终复盘编辑 `long-days.md`。在独立目录中仅准备审核过的公开 Markdown（编号指南、`40_day_band7` 和 Day 1–2 文件），不要传入整个工作目录。安装 `markdown-it-py` 和 `Pillow` 后执行 `python build.py <资料目录>`。构建会检查 40 天课程和 30 个话题是否齐全。检查 `library.js` 的公开内容后，连同 `sw.js` 和站点改动一起发布。站点文件有变化时也要重新构建，以更新离线版本。已有用户联网打开后，关闭所有站点窗口再重新打开以切换缓存。
