# SubSpeechBench 2.0 · 原件准备与参考重建

[English version](README.en.md)

## 从原件重建

这里仅有来源索引、版本校验、筛选规则与离线处理脚本，没有视频、字幕正文、评测预测、识别软件或模型。各来源仅使用一个版本，请先核对许可，由使用者自行取得有权使用的材料。请勿把中间生成的原片、标签或截图一并转发。建议为原件预留至少 31 GB 十进制空间，另留重封装及缓存空间。

以 materials 为材料根目录，按下列方式准备（文件名区分大小写）：

1. **7 部 WebM**：按 [清单](legacy/kit/manifest.json) 的 media 与 captions 链接、filename 取得视频与 VTT，均放到 materials/base_files。出处见 [说明](../NOTICE.md)。
2. **8 部简中 WebM**：按 [来源清单](legacy/local_sources/sources.json) 取得原片 original_media_filename 到 materials/media，发行方字幕 publisher_reference_filename 到 materials/tracks。不使用 MP4 预览或自动字幕。
3. **13 部德语和 1 部英语 MP4**：在 [配对索引](tracks/sources.json) 查看 page、video 和 track。将有权使用的原件放到 materials/paired，分别命名为 id.mp4 与 id.vtt（例如 dw_74457021.mp4 和 dw_74457021.vtt）。英语使用 ipnsigacademy2_captioned.mp4 对应原件，非闭合字幕版本。DW 选择 UT 版 640×360 的未加密播放列表，参考为该课同片长另一版官方德语 VTT。按播放顺序将对应 MPEG-TS 分片的二进制内容送入 FFmpeg 标准输入。Windows PowerShell 勿用文本管道转二进制；如已存为连续的单个 TS，可在命令中以文件名代替 pipe:0 并核对哈希。审核用 FFmpeg 8.1，参数如下：

       ffmpeg -n -f mpegts -i pipe:0 -map 0:v:0 -map 0:a:0 -c copy -bsf:a aac_adtstoasc ID.mp4

在仓库根目录用 Python 3.11+ 运行，输出目录须不存在：

    python rebuild/rebuild25.py materials rebuilt

脚本不联网，校验原件后将本地路径写入 inputs.jsonl，参考写入 reference/all.jsonl 及各片分表，统计见 summary.json。文件缺失或重封装导致指纹不同会拒绝生成，不要绕过校验。输出只引用视频原件，不移动或修改视频。

## 继续生成困难版（可选）

保留原件与上一步的 `rebuilt` 目录，在仓库根目录执行：

    python hard/build.py rebuilt hard-v1

此步骤只处理选中的 14 部整片，不改原版。需要 FFmpeg 和 ffprobe，详见[画面处理、断点继续和配对评分](../hard/README.md)。

## 继续生成极难版或语音对齐版

从仓库根目录按需执行，均使用上面的原版 rebuilt，不依赖 Hard v1：

~~~bash
python extreme/build.py rebuilt extreme-v2
python audio/build.py rebuilt audio-hour
~~~

[极难版依赖与评分](../extreme/README.md) · [语音时间标签与切分说明](../audio/README.md)。仓库对外仅提供时间索引，不含字幕正文；三项扩展均不计入原版时长。

## 评测约定

- 仅把视频交给被测工具。关闭自动加载同名外挂字幕，隔离参考文件；纯视觉与原声辅助分开报。速度按完整输入计，注明首载和连续处理时间。
- 参考保留原文、换行及原序号。仅 timing_score 为 true 时评起止。读取 reference/ignore.jsonl 中的 12 个忽略区间，跨界预测只扣除交集。文字覆盖时长为参考事件时长求和，并非语音净时长。
- DW 以视频首帧为时间零点，不再从参考减去 120 ms。依据相同字幕笔画在画面中的出现和消失检查起止，不用机器识别改写参考。阈值敏感条目不参与时间评分。英文讲座同文连显切点不计时。不同批次质检方式见原始资料，不代表逐字符人工重录或口型同步认证。

重建会保留来源序号，并按审核规则合并连续显示的同文、跳过已知不一致区间。reference/all.jsonl 和单片文件为同一组数据，不要重复计数。时间单位为毫秒，lines 按行保存字幕。部分导入字段如 source_status 属于采集阶段元数据，不作为计分开关。仅使用本页的统一入口，子目录脚本是解析上下游格式的模块。详见[评分方法](../REPORT.md)。
