# 用 Python 重新生成三个三维工程

如果想直接在 Blender 里修改场景，下载 `JLU-Scenes.zip` 即可。这里的步骤供需要调整灯光时序、建造动画、程序化植被或相机路径的人使用。

## 准备输入

在仓库根目录解压 [Releases](https://github.com/aajonaa/JLU-South-Pulse/releases) 中的 `JLU-Build.zip`，保留两个顶层目录。

- `scenes/` 内有夏季基础模型、补充的墙面贴图和三个 HDRI 天空。
- `plan/` 内有相机采样、模型分层、鼎新楼构件网格、路灯位置等场景数据。

输入包从已有的夏季校园网格开始。早期测绘与整理过程没有作为联网依赖。基础模型内另含 [Poly Haven 的 Kloofendal 38d 天空](https://polyhaven.com/a/kloofendal_38d_partly_cloudy_puresky)。动画镜头使用的天空与地表署名见[取材说明](Sources.md)。

## 构建

测试环境为 64 位 CPython 3.11、bpy 4.5.3、NumPy 1.26.4。请在仓库根目录执行。推荐独立的虚拟环境。

```sh
python -m pip install -r requirements.txt
python -X utf8 src/save3d.py map campus tree
```

| 参数 | 输入与场景逻辑 | 输出 |
| --- | --- | --- |
| `map` | [扫描动画](../src/scan.py)拆分校名、地面、楼群和采样点 | `Rebuilt/01-Light-Scan.blend` |
| `campus` | [主场景](../src/campus.py)组合[鼎新楼](../src/erect.py)、[花坛](../src/florist.py)、[湖岸](../src/shore.py)、[天鹅](../src/swans.py)和[路灯](../src/night.py) | `Rebuilt/02-South-Campus.blend` |
| `tree` | [白榆转台](../src/tree.py)从基础场景提取一棵树 | `Rebuilt/03-Elm.blend` |

可单独运行任意一个参数。输出已存在时，先另存或移走该文件。脚本保存后会重新加载每个工程，检查相机、内嵌贴图和关键帧。再次检查已有文件可运行下面的命令。

```sh
python -X utf8 src/save3d.py check-map check-campus check-tree
```

三维构建到可编辑的场景为止。脚本不会重算 1,392 帧，也不会覆盖成片。需要更改字幕时，使用[剪辑手册](Editing.md)中的步骤及解压后的 `Blender/Titles/`。色彩合成、白模与红砖立面的移动分界等后期效果保留在发布的 4K 画面序列中。
