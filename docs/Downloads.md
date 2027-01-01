# 下载和校验

建议先开 [三维场景包](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Scenes.zip) 里的 `Blender/02-South-Campus.blend`。模型、动画、材质和相机都能直接编辑。只看模型时，下载这一个 ZIP 就够了。

## 按用途下载

| 用途 | 下载命令 | 下载量 | 打开或运行 |
| --- | --- | ---: | --- |
| 只改三维模型 | `python tools/fetch.py scenes` | 230.4 MB | `Blender/02-South-Campus.blend` |
| 剪 18.75 秒片头 | `python tools/fetch.py opening` | 4.98 GB | `Blender/04-Opening-Edit.blend` |
| 剪 58 秒正片、片头和声音 | `python tools/fetch.py full` | 15.97 GB | `Blender/00-South-Pulse.blend` 或 `05-Sound-Edit.blend` |
| 用代码构建模型 | `python tools/fetch.py build` | 166.5 MB | [三维构建步骤](Build.md) |
| 以上全部 | `python tools/fetch.py all` | 16.13 GB | 六个剪辑和场景文件，以及三维构建输入 |

命令在仓库根目录执行，使用 Python 3.10 或更高版本，无需登录或安装下载依赖。解压完整工程时建议预留 18 GB 可用空间。默认逐包下载、核对 SHA-256、解压，然后清理本次下载的 ZIP。加上 `--keep` 可保留压缩包，这时请为完整工程预留约 35 GB。

```sh
git clone https://github.com/aajonaa/JLU-South-Pulse.git
cd JLU-South-Pulse
python tools/fetch.py full --list
python tools/fetch.py full
python tools/fetch.py full --check
```

- `--output` 指定解压根目录，脚本会在该目录下建立 `Blender/`。使用 `build` 或 `all` 时，建议保留默认目录，让构建脚本能直接找到 `plan/` 和 `scenes/`。
- 中断后再次执行原命令即可。已解压且通过校验的文件会被跳过。脚本会尝试续传未完成的 ZIP，服务器不支持续传时会重新下载这一包。
- 已经在浏览器中下载了文件，可以用 `python tools/fetch.py full --offline --cache "路径"` 直接读取该目录中的 ZIP。脚本会保留手工放入的文件。
- 如果本地文件与发布版不同，工具会保留本地文件并提示路径。可以用另一个输出目录获取干净副本。建议将改动另存到工作目录。
- `--check` 离线校验所选文件。需要在 Blender 内进一步检查相机、贴图、剪辑条和声音时，先按[构建说明](Build.md)装好 bpy，再执行 `python -X utf8 tools/check_blend.py full`。该命令也支持 `scenes` 和 `opening`。

## 手动下载

[GitHub Release](https://github.com/aajonaa/JLU-South-Pulse/releases/tag/v1.0.0) 中每个 ZIP 都能独立解压。选中的包解压到同一个根目录，让它们合并到同一个 `Blender/` 文件夹。请保留目录名、文件名和帧号。

| 文件 | 内容 | 大小 |
| --- | --- | ---: |
| [JLU-Scenes.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Scenes.zip) | 01–03 三维场景、编辑说明、素材出处和渲染记录 | 230.4 MB |
| [JLU-Build.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Build.zip) | 夏季基础模型、场景网格切片、贴图、天空、相机采样与路灯位置 | 166.5 MB |
| [JLU-Edit.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Edit.zip) | 00、04、05 工程，混音、独立声音和 Titles 工具与参考图 | 380.2 MB |
| [JLU-Graphics.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Graphics.zip) | 1,140 张主图层、46 张片头图层、49 张独立片尾画面及其代理 | 532.1 MB |

只剪片头需要 **Edit、Graphics 和下面的前 9 个画面包**。主画面第 0–400 帧与正片共用。第 401–449 帧的独立收尾保存在 Graphics 包的 `Media/Opening/` 中。手动解压时，Edit 包中的 00 和 05 工程要等全部正片画面到齐后再用。

对于完整的六个 Blender 工程，请下载 **Scenes、Edit、Graphics 和全部 32 个画面包**。每个画面包同时包含原生 3840 × 2160 PNG、25% 和 50% 两套预览。Build 是单独的构建输入，打开成品场景时无需下载。

| 画面包 | 起止帧（含两端） | 在正片中的起始时间 | 帧数 | 大小 |
| --- | ---: | ---: | ---: | ---: |
| [JLU-Plates-0000-0047.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0000-0047.zip) | 0–47 | 00:00.000 | 48 | 453.8 MB |
| [JLU-Plates-0048-0097.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0048-0097.zip) | 48–97 | 00:02.000 | 50 | 454.0 MB |
| [JLU-Plates-0098-0148.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0098-0148.zip) | 98–148 | 00:04.083 | 51 | 455.9 MB |
| [JLU-Plates-0149-0188.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0149-0188.zip) | 149–188 | 00:06.208 | 40 | 454.0 MB |
| [JLU-Plates-0189-0230.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0189-0230.zip) | 189–230 | 00:07.875 | 42 | 448.6 MB |
| [JLU-Plates-0231-0269.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0231-0269.zip) | 231–269 | 00:09.625 | 39 | 458.7 MB |
| [JLU-Plates-0270-0312.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0270-0312.zip) | 270–312 | 00:11.250 | 43 | 451.6 MB |
| [JLU-Plates-0313-0355.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0313-0355.zip) | 313–355 | 00:13.042 | 43 | 445.9 MB |
| [JLU-Plates-0356-0400.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0356-0400.zip) | 356–400 | 00:14.833 | 45 | 448.4 MB |
| [JLU-Plates-0401-0453.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0401-0453.zip) | 401–453 | 00:16.708 | 53 | 469.6 MB |
| [JLU-Plates-0454-0499.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0454-0499.zip) | 454–499 | 00:18.917 | 46 | 473.8 MB |
| [JLU-Plates-0500-0541.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0500-0541.zip) | 500–541 | 00:20.833 | 42 | 467.6 MB |
| [JLU-Plates-0542-0580.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0542-0580.zip) | 542–580 | 00:22.583 | 39 | 460.7 MB |
| [JLU-Plates-0581-0620.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0581-0620.zip) | 581–620 | 00:24.208 | 40 | 467.5 MB |
| [JLU-Plates-0621-0657.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0621-0657.zip) | 621–657 | 00:25.875 | 37 | 471.1 MB |
| [JLU-Plates-0658-0694.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0658-0694.zip) | 658–694 | 00:27.417 | 37 | 472.2 MB |
| [JLU-Plates-0695-0731.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0695-0731.zip) | 695–731 | 00:28.958 | 37 | 457.6 MB |
| [JLU-Plates-0732-0773.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0732-0773.zip) | 732–773 | 00:30.500 | 42 | 478.1 MB |
| [JLU-Plates-0774-0812.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0774-0812.zip) | 774–812 | 00:32.250 | 39 | 458.0 MB |
| [JLU-Plates-0813-0852.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0813-0852.zip) | 813–852 | 00:33.875 | 40 | 474.3 MB |
| [JLU-Plates-0853-0897.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0853-0897.zip) | 853–897 | 00:35.542 | 45 | 466.6 MB |
| [JLU-Plates-0898-0953.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0898-0953.zip) | 898–953 | 00:37.417 | 56 | 468.8 MB |
| [JLU-Plates-0954-0999.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-0954-0999.zip) | 954–999 | 00:39.750 | 46 | 466.5 MB |
| [JLU-Plates-1000-1044.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1000-1044.zip) | 1000–1044 | 00:41.667 | 45 | 462.8 MB |
| [JLU-Plates-1045-1084.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1045-1084.zip) | 1045–1084 | 00:43.542 | 40 | 467.6 MB |
| [JLU-Plates-1085-1132.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1085-1132.zip) | 1085–1132 | 00:45.208 | 48 | 465.4 MB |
| [JLU-Plates-1133-1185.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1133-1185.zip) | 1133–1185 | 00:47.208 | 53 | 470.6 MB |
| [JLU-Plates-1186-1234.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1186-1234.zip) | 1186–1234 | 00:49.417 | 49 | 467.0 MB |
| [JLU-Plates-1235-1277.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1235-1277.zip) | 1235–1277 | 00:51.458 | 43 | 475.1 MB |
| [JLU-Plates-1278-1316.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1278-1316.zip) | 1278–1316 | 00:53.250 | 39 | 463.2 MB |
| [JLU-Plates-1317-1354.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1317-1354.zip) | 1317–1354 | 00:54.875 | 38 | 470.8 MB |
| [JLU-Plates-1355-1391.zip](https://github.com/aajonaa/JLU-South-Pulse/releases/download/v1.0.0/JLU-Plates-1355-1391.zip) | 1355–1391 | 00:56.458 | 37 | 457.8 MB |

## 校验文件

[ZIP 校验表](../checksums/SHA256SUMS) 记录 36 个压缩包的 SHA-256。[逐文件校验表](../checksums/files.sha256) 对应解压后的 5,755 个文件。脚本按所选用途读取[版本清单](../checksums/archives.json)，不会安装其他版本的文件。

## English

For the editable models only, download **JLU-Scenes.zip**. For the sequencer, clone the repository and run `python tools/fetch.py full` from the project root. Use `opening` for the standalone short, `build` for procedural inputs, and `all` for both the editing projects and build inputs. Python 3.10+ is sufficient for the download tool. It checks every package and file, skips verified files, and preserves local edits. Use `--list` for a size estimate or `--check` to check an existing extraction offline.
