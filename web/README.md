# 网页桌宠

[和尼莫玩](https://shiftw041.github.io/DesktopCorgi/) · [动作演示](https://shiftw041.github.io/DesktopCorgi/#actions) · [360° 环视](https://shiftw041.github.io/DesktopCorgi/#360)

打开网页就能摸头、拖动尼莫、用蓝蝴蝶逗它，或点「钓传奇」看完整钓鱼过程。点小喇叭开启原声。开启「键盘联动」后，尼莫会响应当前页的按键，网页不记录输入内容。

- [解压即用版](https://github.com/shiftw041/DesktopCorgi/releases/download/v3.1.0/DesktopCorgi-offline.zip) 请完整解压，保留同目录的 `assets`，打开 `Nemo.html`。
- [单文件版](https://github.com/shiftw041/DesktopCorgi/releases/download/v3.1.0/Nemo.html) 可直接在浏览器中离线打开。
- 两个版本都有 17 个动作和逐角度环视，不依赖 WebGL。在线版还可在「360° 环视」里选择「实时 3D」，按需下载约 16 MB 的三维模型，需要 WebGL 2。

## 本地开发

从仓库根目录执行 `python -m http.server 8000 --directory docs`，打开 <http://localhost:8000/> 即可预览。

- `python web/offline.py` 生成 `desktop/Nemo.html` 和 `desktop/DesktopCorgi-offline.zip`。
- 修改 `web/viewer.mjs` 后，执行 `npm --prefix web install` 和 `npm --prefix web run build` 重建实时三维播放器。
- 已有桌宠的模型数据与 `work/plush.dll` 时，执行 `python web/bake_web.py` 可重新渲染环视、转头与敲键盘素材。
