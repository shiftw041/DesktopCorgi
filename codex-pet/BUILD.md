# 重绘尼莫

使用伙伴只需复制 [nemo](nemo) 文件夹。下面的命令用于修改动画，在 `codex-pet` 分支的仓库根目录运行。

## 校验现有伙伴

装有 Python 和 Pillow 就能检查图片尺寸、九行帧数、边缘留白、透明空格和跑动方向。

```powershell
python codex-pet/validate.py
python codex-pet/validate.py "$env:USERPROFILE\.codex\pets\nemo"
```

## 从模型渲染

使用 Windows x64、Python 和 MinGW-w64 的 g++。准备[尼莫原版打印模型](https://makerworld.com.cn/zh/models/610170-meng-shou-pai-dui-01-ke-ji-ni-mo-geng-xin-jie-ya-s#profileId-544960)的 ZIP，内含单个二进制 STL。将其命名为 `nemo.zip` 放到仓库根目录。原始压缩包不随分支分发。

```powershell
python -m pip install numpy==1.26.4 scipy==1.13.1 Pillow==10.3.0 fast-simplification==0.1.12 scikit-image==0.24.0
g++ -std=c++17 -O3 -shared -static -o work/split.dll src/split.cpp
g++ -std=c++17 -O3 -shared -static -o work/plush.dll pet/plush.cpp
python src/source.py nemo.zip
python src/section.py
python src/parts.py
python codex-pet/render.py
python codex-pet/validate.py
```

`render.py` 会重新生成 `codex-pet/nemo`、分支预览图和 `check/companion` 下的逐帧检查图。行号从 0 到 8，依次为待机、向右跑、向左跑、挥爪、跳跃、沮丧、等待、工作、审阅。

修改姿势后可执行 `python codex-pet/render.py 7 8` 单独重绘工作和审阅两行，其余行复用检查图。向左跑始终镜像向右跑。若改了模型或光照，执行不带参数的命令重绘全部九行。
