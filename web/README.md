# 尼莫动作预览

[在线预览](https://shiftw041.github.io/DesktopCorgi/) · [离线 HTML](https://github.com/shiftw041/DesktopCorgi/releases/download/v3.1.0/Nemo.html)

仓库根目录执行 `python -m http.server 8000 --directory docs`，打开 <http://localhost:8000/> 即可预览。网页只在点播时读取视频，打开三维视图时才加载模型。

- 修改 `web/viewer.mjs` 后，执行 `npm --prefix web install` 和 `npm --prefix web run build` 重新打包三维播放器。
- 执行 `python web/offline.py` 将页面、17 个动作、原声、参考图和模型嵌入 `desktop/Nemo.html`，可以断网打开。
- `docs/assets/motions.json` 记录每个动作的帧数、连播顺序与取景范围。三维文件 `docs/assets/Nemo-Plush.glb.gz` 用 gzip 压缩，解压后可导入 Blender。
