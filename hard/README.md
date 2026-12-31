# SubSpeechBench Hard v1

[English version](README.en.md)

从 2.0 的 29 部原片中选出 [14 部完整视频](selection.json)，在本地制作低画质和图文干扰版。**2:49:44.222 是同源复测时长，不是新收集的原片。** 每部只生成一个困难版本，不剪辑、不重新烧录对白。原版与困难版分开跑，才能比较同一条字幕在画质变化前后的表现。

| 画面字幕 | 部数 | 时长 | 参考条数 | 可评起止 | 多行 |
|---|---:|---:|---:|---:|---:|
| 简中 | 3 | 40:02.870 | 1,164 | 953 | 0 |
| 繁中 | 2 | 28:58.296 | 863 | 855 | 0 |
| 英文 | 2 | 49:33.768 | 585 | 555 | 395 |
| 德文 | 6 | 28:29.080 | 498 | 482 | 307 |
| 韩文 | 1 | 22:40.208 | 337 | 316 | 0 |
| **合计** | **14** | **2:49:44.222** | **3,447** | **3,161** | **702** |

## 从原件到困难版

在仓库或完整评测包根目录执行。需要 Python 3.11+、FFmpeg 和 ffprobe（测试版本 8.1，包含 libx264）。构建不需要 GPU、系统字体、识别模型或联网服务。

1. 已有 2.0 的 `rebuilt` 和原件，直接跳到第 3 步。否则按[重建说明](../rebuild/README.md)取得有权使用的材料。可用下列命令下载 7 部 Commons 原件和字幕到 `materials/base_files`（会额外生成一份预览目录）。其余 22 部按来源清单自行取得，本仓库不代为分发。
2. 用 2.0 脚本重建 29 部标准测试集。不要移动原件，清单引用其绝对路径。
3. 用 `build.py` 生成 Hard，建议额外预留 10 GB。原件和标准版不被覆盖。

```bash
# 1. Optional: only the 7 Commons sources
python rebuild/legacy/kit/prepare.py --source materials/base_files --out commons-check --download
# 2. After preparing all remaining materials
python rebuild/rebuild25.py materials rebuilt
# 3. Hard v1
python hard/build.py rebuilt hard-v1
```

意外中断后使用 `python hard/build.py rebuilt hard-v1 --resume`。使用同一版本、同一环境与原目录，已验证的成片按哈希复用，未完成的单片从头重做。不要让两个进程写入同一目录。只把 `hard-v1/inputs.jsonl` 中列出的 14 个 MKV 交给识别工具。参考、统计和结果文件不能传给识别工具。

- `video/`：H.264 + 原音频流。只取第一路画面与原声，不附带外挂字幕、章节及输入元数据。
- `reference/`：沿用原片字幕、换行、可评时间标志和 2 个忽略区间。以视频首帧为零点，不要重复修正 DW 的 120 ms 封装偏移。
- `job.json`：记录配方、FFmpeg 版本和代码指纹。每条记录 `verified/<id>.json` 包含原件及输出 SHA-256、音频包内容摘要、视频和音频包数及最大 PTS 偏差。按呈现顺序核对全部视频包时间，逐包核对音频内容及时间；容器毫秒量化容差 1 ms。成功生成 `COMPLETE.json` 才是完整构建。

## 画面如何处理

按原始视频 PTS 每 45 秒切换一次，180 秒循环，片尾不足一轮就结束。各阶段共享轻微拖影（前帧 1/6、当前帧 5/6）。等比缩小到最高 900p，360p 不放大，保留帧率和原始显示位置。统一用 x264 veryfast / CRF 28 编码，CRF 不是固定码率。

| 周期内时间 | 干扰类型 | 处理与新增元素 |
|---|---|---|
| 0–45 秒 | 翻录 | 模糊、色度错位、亮度量化、半透明台标 |
| 45–90 秒 | 模拟电视 | 扫描线、时变亮度与色度噪声、闪烁 LIVE 标记 |
| 90–135 秒 | 低反差 | 提亮、降对比度及饱和度、色块、量化、NEWS 信息条 |
| 135–180 秒 | 混合 | 模糊、暗化、错色、色块、量化、扫描线、噪声和角标叠加 |

新增图文由[点阵绘制脚本](overlays.py)生成，限于画面上方 20%，属于非对白干扰，不加入参考。原台标、姓名条和背景文字照常保留。噪声种子取原片 SHA-256 的前 7 个十六进制字符；具体参数见[滤镜脚本](degrade.py)。不同 FFmpeg、编码器构建和处理器可能导致成片不同，跨平台不承诺逐字节一致。报告时请保留版本和本地校验记录。

## 评分与对照

```bash
python -m pip install opencc-python-reimplemented==0.1.7
python hard/score_hard.py hard-v1 pred-hard hard-report.json --clean-predictions pred-clean
```

- 两组分别使用相同的模型和配置。预测格式沿用[标准版](../README.md#运行评分)，每片一个 `<video_id>.jsonl`，时间单位秒。没有任何输出时提供空文件。Hard 目录必须恰好包含所选 14 部，不能混入其他 15 部。报告文件须不存在。
- 对照目录可传入原版全部 29 部的预测，脚本只取同源 14 部；不传 `--clean-predictions` 时只评困难版。两套视频 ID 相同，务必分开保存预测，避免缓存串用。
- 报告包含总体、分语种和逐片评分。`comparison.hard_minus_clean` 是困难版减原版的比率差，乘 100 得到百分点。例：整条准确率差 −0.06 表示下降 6 个百分点。丢失率和 CER 越低越好。分别报告视觉与 ASR 辅助结果，不将转码、重建和评分耗时计入推理。
- 标准版榜单不含 Hard。两组画面来自相同视频，不可合并当成独立数据；不同阶段对应不同内容，也不能把分数差归因于单个滤镜。该测试不衡量动态字幕追踪，也不等同于真实老片实测。

## English quick start

Rebuild the original 29 videos following the [source guide](../rebuild/README.md), then run `python hard/build.py rebuilt hard-v1`. This creates 14 full-length derivatives (2 h 49 min 44 s) with original audio, preserved timing and four alternating impairment profiles. Use the same extraction settings on the clean and degraded inputs. The scorer above compares only the 14 matched titles. The published 2.0 scores are **not** Hard results.

[Apache-2.0](../LICENSE) 适用于自有脚本和原创说明。原片、字幕和衍生视频不包含在公开包内，请按[来源与许可](../NOTICE.md)自行核对使用范围。
