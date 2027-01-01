# 从校名石出发 · JLU South Pulse

**吉林大学前卫南区的 58 秒 Blender 动画。** 从校名石上的四个字出发，俯瞰校园，看鼎新楼从线框变成红砖建筑，再从连廊飞往清湖。傍晚，315 盏路灯依次点亮，镜头回到石头背面的八字校训。

![由蓝色道路与金色建筑构成的吉林大学前卫南区三维校园](docs/poster.jpg)

[工程下载](https://github.com/aajonaa/JLU-South-Pulse/releases) · [镜头与素材来源](docs/Sources.md) · [剪辑手册](docs/Editing.md) · [三维构建](docs/Build.md) · [渲染记录](docs/RenderReport.md)

**Blender 4.5.3 LTS** · Cycles · 3840 × 2160 · 24 fps · 正片 1,392 帧 · 片头 450 帧

## 先打开哪个文件

如果只想在校园里看模型，下载发布页的 **JLU-Scenes.zip**，解压后打开 `Blender/02-South-Campus.blend`。转到第 **887** 帧看清湖的一黑一白两只天鹅。数字键盘 0 切换相机视角，F12 渲染当前帧。材质和天空已经打包，查看三维场景无需安装 Python。

| 工程 | 可以修改的内容 | 建议查看的帧 |
| --- | --- | --- |
| 01 · Light Scan | 校名光绘、楼群分层、测绘光圈与相机路径 | 42、127、214 |
| 02 · South Campus | 鼎新楼生长、连廊穿行、湖岸、天鹅与夜间照明 | 270、410、887、1242、1364 |
| 03 · Elm | 白榆原型与透明背景转台 | 534–612 |
| 00 · South Pulse | 正片时间轴、三维场景副本、独立片头 | 0–1391 |
| 04 · Opening Edit | 18.75 秒片头与独立收尾 | 0–449 |
| 05 · Sound Edit | 正片和片头的配乐及 73 条独立音效 | 两个场景分别混音 |

三维场景与剪辑时间轴分开保存。修改模型后，需重新渲染受影响的画面并替换剪辑素材。剪辑工程依赖 `Blender/Media`，请保留各压缩包中的目录结构。Git 仓库内提供脚本和文档，大型工程与画面序列放在 Releases。

![从校名石、建造镜头、清湖到日落的成片画面](docs/frames.jpg)

## 制作与署名

影片取材于吉林大学前卫南区。本项目是独立的艺术重建，校园结构、比例、植被和照明含概略建模及艺术处理。项目统计只描述模型。影片中的 84 组建筑网格、5,283 处乔木点位和 315 盏路灯均按工程计算。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，相关衍生地图数据遵循 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。远景地表使用 [EOxCloudless by EOX IT Services GmbH](https://cloudless.eox.at/)，Contains modified Copernicus Sentinel data 2016，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。HDRI 与表面纹理来自 [Poly Haven](https://polyhaven.com/license)。详细出处与处理方式见[素材说明](docs/Sources.md)。

仓库未为原创部分另行授予开放许可。第三方资产及标识保留各自的权利和许可。未附带系统字体。

## English

An independent 58-second Blender animation of Jilin University's Qianwei South Campus in Changchun, China. For the models, extract **JLU-Scenes.zip** from [Releases](https://github.com/aajonaa/JLU-South-Pulse/releases) and open `Blender/02-South-Campus.blend`. Try frame **887** for the swans on Qing Lake or **1242** for the illuminated campus. The three 3D scenes contain packed textures. The video sequencer projects require the media archives. See [production notes](docs/Editing.md) and [data credits](docs/Sources.md).
