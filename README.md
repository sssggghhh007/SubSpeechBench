# SubSpeechBench · 原生硬字幕提取与语音对齐

**[English guide and results](README.en.md)** · [Rebuild](rebuild/README.en.md) · [Metrics](REPORT.en.md#metrics) · [Extreme](extreme/README.en.md) · [Audio Hour](audio/README.en.md)

[GitHub](https://github.com/sssggghhh007/SubSpeechBench) · [ModelScope](https://modelscope.cn/datasets/sssggghhh/SubSpeechBench) · [Hugging Face](https://huggingface.co/datasets/sssggghhh/SubSpeechBench) · [更新日志](CHANGELOG.md) · [完整报告](REPORT.md)

SubSpeechBench 收录 29 部带原声的完整视频，涵盖烹饪、汽车评测、新闻访谈、旅行、讲座和德语教学节目。字幕在发行时就已嵌入画面，主要位于固定区域。片中的台标、姓名条、路牌和背景文字均来自原片，没有另加水印、烧录字幕或替换音轨。参考答案来自发行方或原数据集提供的独立字幕轨。

A multilingual benchmark for extracting burned-in subtitles from full videos. Compare text accuracy, missed cues, subtitle timing and throughput.

| 评测集 | 规模 | 评测内容 |
|---|---|---|
| [原版 2.0](rebuild/README.md) | 29 部 · 6:08:59.692 · 8,442 条 | 文字、分行、画面切点与处理速度 |
| [Hard v1](hard/README.md) | 14 部 · 2:49:44.222 | 低画质与图文干扰 |
| [Extreme v2 极难版](extreme/README.md) | 16 部 · 3:00:03.165 · 3,693 条 | 强压缩、滚动文字、移动水印与遮挡 |
| [Audio Hour v1](audio/README.md) | 11 段 · 1:00:06.100 · 1,329 条语音边界 | 实际发声时间与输出文本对齐 |

后三组均来自原版，时长不可累加。先按[重建指南](rebuild/README.md)取得有权使用的原片及字幕。已有 2.0 的 rebuilt 目录即可直接运行，每项一条命令：

~~~bash
python extreme/build.py rebuilt extreme-v2
python audio/build.py rebuilt audio-hour
~~~

## 原版 29 部 · 全量结果

| 方案 | 整条正确率 ↑ | 丢失率 ↓ | 字精确率 ↑ | 字召回率 ↑ | 双端 ±100 ms ↑ | 联合准确率 ↑ | RTF ↓ | 倍速 ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 96.07% | 1.67% | 92.00% | 97.55% | 90.67% | 88.97% | 0.100 | 10.03× |
| SubSpeechFlow | 90.23% | 3.21% | 93.77% | 96.92% | 93.86% | 87.74% | 0.312 | 3.20× |
| FlowOCR | 81.39% | 15.06% | 93.90% | 87.60% | 59.87% | 58.60% | 0.101 | 9.91× |
| SubLift | 60.79% | 22.59% | 84.79% | 52.91% | 44.48% | 38.55% | 0.120 | 8.34× |
| WeSubtitle GPU | 14.91% | 75.88% | 85.80% | 25.35% | 5.88% | 2.67% | — | — |

Lite 的整条正确率和处理速度最高。完整版的双端达标率更高，额外段也更少（177 对 1,141）。字幕出现、消失时间不等于实际发声时间。WeSubtitle GPU 成功输出 19/29 部，其余按空预测评分，不报完整批次速度。其余方案均输出 29/29 部。

## 极难版 16 部 · 全量结果

| 方案 | 整条正确率 ↑ | 丢失率 ↓ | 字精确率 ↑ | 字召回率 ↑ | 双端 ±100 ms ↑ | 联合准确率 ↑ | RTF ↓ | 倍速 ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 72.43% | 19.25% | 74.84% | 82.61% | 62.74% | 58.68% | 0.115 | 8.70× |
| SubSpeechFlow-Lite | 69.65% | 21.72% | 26.33% | 72.88% | 57.06% | 53.44% | 0.049 | 20.43× |

**为什么极难版反而更快？** Lite 处理同一批 16 部原片为 **12.94×**，处理预先降至 288–360p、转为 H.264 的极难版为 **20.43×**。水印和滚动文字让识别更难，但低分辨率输入减少了解码等待和检测耗时。约 93% 的净节时来自 4 部原为 4K 的视频。倍速不含预先转码和模型加载时间，不能与原版 29 部的 10.03× 直接比较，也不代表算法本身提速。[同片耗时明细](extreme/README.md#lite-同片测速)

两组都保留原声、未启用 ASR。完整版少输出 2,711 条未匹配段，字精确率比 Lite 高 48.51 个百分点。此组用于开发回归，不是独立盲测。[分语种、首载和连续耗时](extreme/README.md)

完整版在原版榜单使用最近一次跑满 29 部的实测配置。极难版使用更新的完整版配置，尚无该配置的原版全量成绩。两个榜单分别计分，不用部分复测或缓存回放补齐。

## 语音边界 · Audio Hour

语音边界采用 GPT-6.3 Astra 听辨，结合逐词对齐、语音活动检测、声学复核和人工抽检。据项目团队反馈，人工抽检 30 条，样本平均边界误差在 50 ms 以内。这不是全量精度保证。可用于评估导出的音频与文本能否对齐，以及用于 ASR 训练前还需要哪些清洗和复核。 [标签说明与评分](audio/README.md) · [时间标签](audio/boundaries.jsonl)

## 原版分语种成绩

时间指标要求对应端误差 ≤ 100 ms，联合要求文字与两端均正确。分行正确率只统计多行参考。比率按分组累计计数计算。

### 简中

| 方案 | 整条 | 丢失 ↓ | 字精确 | 字召回 | 起点 | 终点 | 双端 | 联合 | 分行正确 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 98.70% | 0.84% | 97.56% | 99.65% | 95.22% | 94.27% | 91.11% | 90.90% | — |
| SubSpeechFlow | 95.63% | 1.05% | 96.21% | 99.15% | 98.65% | 98.80% | 98.31% | 95.10% | — |
| FlowOCR | 90.48% | 7.54% | 92.59% | 92.97% | 89.12% | 87.10% | 84.62% | 83.79% | — |
| SubLift | 90.23% | 4.00% | 99.03% | 96.98% | 81.03% | 82.01% | 69.57% | 65.92% | — |
| WeSubtitle GPU | 0.00% | 100.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | — |

### 繁中

| 方案 | 整条 | 丢失 ↓ | 字精确 | 字召回 | 起点 | 终点 | 双端 | 联合 | 分行正确 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 99.18% | 0.63% | 98.47% | 99.39% | 99.36% | 99.36% | 99.36% | 99.18% | — |
| SubSpeechFlow | 85.77% | 10.06% | 88.66% | 90.28% | 87.27% | 87.36% | 85.16% | 83.42% | — |
| FlowOCR | 33.73% | 65.10% | 91.46% | 35.94% | 24.36% | 33.70% | 24.18% | 23.90% | — |
| SubLift | 36.63% | 41.34% | 28.83% | 40.10% | 52.84% | 52.47% | 47.16% | 33.33% | — |
| WeSubtitle GPU | 90.12% | 7.52% | 91.64% | 92.85% | 12.64% | 92.49% | 12.64% | 12.27% | — |

### 英语

| 方案 | 整条 | 丢失 ↓ | 字精确 | 字召回 | 起点 | 终点 | 双端 | 联合 | 分行正确 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 91.11% | 7.86% | 99.34% | 94.88% | 88.65% | 88.47% | 83.60% | 82.88% | 95.95% |
| SubSpeechFlow | 93.33% | 5.98% | 97.32% | 95.10% | 94.59% | 95.50% | 93.69% | 92.97% | 94.18% |
| FlowOCR | 89.91% | 7.35% | 99.37% | 91.17% | 72.97% | 95.14% | 72.79% | 70.99% | 89.37% |
| SubLift | 8.38% | 90.94% | 77.01% | 5.04% | 8.83% | 9.01% | 8.47% | 8.11% | 0.00% |
| WeSubtitle GPU | 0.00% | 100.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |

### 德语

| 方案 | 整条 | 丢失 ↓ | 字精确 | 字召回 | 起点 | 终点 | 双端 | 联合 | 分行正确 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 89.53% | 2.15% | 81.20% | 97.17% | 94.71% | 93.74% | 91.05% | 85.27% | 93.71% |
| SubSpeechFlow | 82.06% | 2.15% | 89.84% | 98.18% | 94.23% | 93.74% | 90.28% | 78.15% | 85.18% |
| FlowOCR | 81.59% | 8.13% | 92.23% | 89.74% | 10.30% | 0.67% | 0.10% | 0.10% | 84.73% |
| SubLift | 27.94% | 2.80% | 92.44% | 60.37% | 28.68% | 27.05% | 7.70% | 2.12% | 0.00% |
| WeSubtitle GPU | 24.77% | 5.05% | 92.25% | 62.25% | 24.64% | 94.71% | 24.64% | 4.33% | 0.00% |

### 韩语

| 方案 | 整条 | 丢失 ↓ | 字精确 | 字召回 | 起点 | 终点 | 双端 | 联合 | 分行正确 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 88.43% | 2.89% | 91.49% | 97.20% | 88.52% | 88.25% | 80.77% | 75.30% | — |
| SubSpeechFlow | 72.89% | 6.14% | 94.16% | 94.25% | 94.26% | 93.46% | 92.26% | 71.43% | — |
| FlowOCR | 85.30% | 6.87% | 90.18% | 93.17% | 84.25% | 85.58% | 77.44% | 71.43% | — |
| SubLift | 0.00% | 83.73% | 2.30% | 0.16% | 12.42% | 11.88% | 8.95% | 0.00% | — |
| WeSubtitle GPU | 0.00% | 100.00% | — | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | — |

## 数据分布

| 画面字幕 | 视频 | 输入时长 | 参考字幕 | 可评时间 | 多行 |
|---|---:|---:|---:|---:|---:|
| 简体中文 | 8 | 2:47:02.249 | 4,854 | 3,263 | 0 |
| 繁体中文 | 4 | 0:37:53.759 | 1,103 | 1,092 | 0 |
| 英语 | 2 | 0:49:33.768 | 585 | 555 | 395 |
| 韩语 | 2 | 0:54:29.916 | 830 | 749 | 0 |
| 德语 | 13 | 1:00:00.000 | 1,070 | 1,039 | 668 |
| 合计 | 29 | 6:08:59.692 | 8,442 | 6,698 | 1,063 |

四种语言分五组报告，简繁中文分别统计。视频总时长约 6 小时 9 分，参考字幕显示时长合计 5:10:02.352。德语选用 13 部完整节目，合计恰好一小时。英语包含普通话原声配英文字幕的样本，繁体中文来自粤语节目。分组以画面文字为准，不以原声语种为准。

英语和韩语各只有两部视频，德语集中于同一系列。分组成绩不宜直接推广到整个语种。

## 被测项目

| 项目 | 本次配置 |
|---|---|
| [SubSpeechFlow-Lite](https://github.com/sssggghhh007/SubSpeechFlow-Lite) | 团队开源版，本次使用纯视觉配置。 |
| **SubSpeechFlow** | 团队自研完整版，本次使用纯视觉配置。 |
| [FlowOCR](https://github.com/caca2331/FlowOCR) | 1.3.0，CUDA 推理；韩语采用对应识别模型。 |
| [SubLift](https://github.com/Hudea/SubLift) | 基于 [062ba279](https://github.com/Hudea/SubLift/commit/062ba279d410c60ac92a8af9e51eb3128ce7ce33) 的 CUDA 适配构建。29 份结果已保存，退出阶段出现 CUDA 异常。 |
| [WeSubtitle](https://github.com/wenet-e2e/wesubtitle) | GPU 适配配置，每三帧采样。有 10 部空裁剪失败，按空预测评分。 |

测试在 NVIDIA DGX Spark 上分时运行，各方案在批次内复用模型。成绩为本次适配的实测结果，不代表上游默认配置或官方成绩。详细运行参数与分段耗时见[报告](REPORT.md)和[速度表](speed.csv)。

## 评分方法

**先按时间配对，再比文字。** 对参考和预测同时扣除 12 个指定忽略区间，完全落入其中的正时长预测不计入有效输出。时间交并比 IoU = 重叠时长 ÷ 两段并集时长。只有 IoU ≥ 0.5 才能配对；按时间顺序一对一匹配，先取最多配对，再取 IoU 总和最大的一组。没配上的参考算丢失，没配上的有效输出算额外段。错位、拆段、合并都可能影响配对。

**再统一文字。** 对两边做 Unicode NFKC 和大小写折叠，只保留字母及数字。中文用 OpenCC tw2s 统一简繁及对应异体字，不替换同音字。标点、空格不计入文字分，换行单独评价。英文等按字符计，不按单词计。

### 字幕段与时间

| 指标 | 计算方式 |
|---|---|
| 成功输出 | 表中数字是尝试处理的 29 部视频中成功生成结果的部数。失败视频的参考字幕仍参与评分。 |
| 整条正确率 | 已配对且规范化后全文相同的段数 ÷ 全部参考段数。匹配后整条正确率则只除以已配对段数。 |
| 丢失率 | 未配对参考段数 ÷ 全部参考段数，即 1 − 段召回率。每小时额外段数 = 未配对有效输出段数 ÷ 输入视频小时数。 |
| 段精确率 / 段召回率 | 分子均为配对段数，分别除以有效输出段数、参考段数。段 F1 = 2 × 配对段数 ÷（有效输出段数 + 参考段数）。 |
| 起点 / 终点达标率 | 已配对且相应边界绝对误差 ≤ 100 毫秒的可评段数 ÷ 全部可评时间段数。对应 start100、end100。 |
| 时间戳达标率 | 起点和终点均达标的可评段数 ÷ 全部可评时间段数（time100）。不要求文字正确。 |
| 文本与时间戳联合准确率 | 两端均达标且文字全对的可评段数 ÷ 全部可评时间段数（joint100）。 |
| 多行文本正确率 / 保留换行正确率 | 在 1,063 条英德多行参考中，分别统计拼接后文字全对、逐行文字及断行位置都正确的条数，再除以多行参考条数。 |

以上时间指标只用 timing_score 为真的参考。起止误差按原视频时间轴计算，未配对也计入分母，算不达标。例如开始晚 80 毫秒、结束早 120 毫秒，只算起点达标，即使文字全对也不算联合达标。

### 字符与编辑距离

每对字幕按 Levenshtein 最小编辑距离对齐，插入、删除、替换各计 1 次；编辑数相同时取正确字符最多的路径。漏段字符计删除，额外段字符计插入。全量参考为 139,292 个规范化字符。

| 指标 | 计算方式 |
|---|---|
| 字精确率 / 字召回率 | 分子均为配对后正确字符数，分别除以所有有效输出字数、参考字数。 |
| 字 F1 | 2 × 正确字符数 ÷（有效输出字数 + 参考字数）。 |
| 对齐字符错误率（CER） | 各参考段与匹配预测的编辑距离之和 ÷ 参考字数；漏段按空文本计算，本列不含额外段。两种 CER 都越低越好。 |
| 全文 CER | 每部片分别按时间拼接参考和有效预测，求编辑距离后跨片相加，再除以参考总字数。包含额外输出，可超过 100%。CSV 的 acc = 1 − 全文 CER，不等于字精确率。 |

### 速度与汇总

- 首次加载是处理第一部时实测的模型构造耗时；后续加载包括换语种、续跑等初始化。净处理时间 = 各片墙钟时间之和 − 首次及后续加载，保留解码、检测、识读、建轨与导出。整批耗时另按进程起止时间计算。
- RTF = 净处理时间 ÷ 输入视频时长；倍速 = 输入视频时长 ÷ 净处理时间。若有失败，相关分组不报速度。
- 总榜先加总各项计数，再计算比例。没有分母或没有完整记录的项目用 — 表示。

## 运行评分

[清单](manifest.jsonl) 每行对应一部视频，列出来源页、片长、分辨率、语种、校验值和评测条数。'source' 字段相对于 [rebuild](rebuild/) 目录。请按[重建指南](rebuild/README.md) 从原发布方取得有权使用的视频与字幕轨，准备好 materials 目录。仓库不托管第三方原片或字幕正文。

使用 Python 3.11 或更高版本，在仓库根目录执行：

~~~bash
python rebuild/rebuild25.py materials rebuilt
python -m pip install opencc-python-reimplemented==0.1.7
~~~

只把 rebuilt/inputs.jsonl 中列出的视频交给被测工具，禁用外挂字幕自动加载。将预测按视频 ID 保存为 predictions/VIDEO_ID.jsonl，UTF-8 编码，每行一个对象，时间单位为秒，换行保存在 text 中。以下仅为格式示例：

~~~json
{"start": 1.25, "end": 3.8, "text": "第一行\n第二行"}
~~~

每部一个文件，失败时保留空文件并另记原因。评分目录必须包含全部 29 个 ID。输出路径须不存在。

~~~bash
python score.py rebuilt predictions output.json
~~~

[评分脚本](score.py)的结果分为 all、by_language 和 videos。已发布的[质量统计](quality.csv)、[耗时统计](speed.csv)和[逐片记录](per_video.csv)中，比率以小数表示（如 0.95 表示 95%，CER 可超过 1），时间列以秒为单位，空值表示不适用或未取得。文件指纹见 [SHA256SUMS](SHA256SUMS)。

## English guide

**Speed note.** Lite ran at 12.94× on the same 16 originals and 20.43× on their pre-encoded 288–360p H.264 derivatives. Lower input and detection costs outweighed extra OCR work. Four originally 4K titles accounted for about 93% of the time saved. These rates exclude video preparation and model loading; the 29-video baseline uses a different selection.

Build the authorized 2.0 originals first. Run `python extreme/build.py rebuilt extreme-v2` for the 16-video stress test or `python audio/build.py rebuilt audio-hour` for 11 speech-alignment clips. See [Extreme v2](extreme/README.md) and [Audio Hour v1](audio/README.md). These are overlapping tracks, not additional independent footage. The full system on the original leaderboard is the latest complete 29-video run, not the configuration tested on Extreme.

**[Hard v1](hard/README.md#english-quick-start)** is an optional paired robustness track: 14 of the same videos, 3,447 cues, original audio and deterministic visual impairments. Run `python hard/build.py rebuilt hard-v1` after rebuilding 2.0.

SubSpeechBench 2.0 evaluates native burned-in subtitle extraction from full videos. It includes 29 videos, four languages, five script-language groups and 8,442 reference cues. We report exact-cue accuracy, missed cues, character precision and recall, timestamp accuracy (±100 ms), joint text-and-time accuracy, and runtime. Source media and subtitle tracks are not redistributed; users should verify licensing before obtaining and rebuilding materials.

## 版本与使用范围

2.0 使用原生硬字幕，替代[第一版受控合成测试](https://github.com/sssggghhh007/SubSpeechBench/tree/87345b25a2ca49907d36bdf0fcbcb37ce5adc55d)。两版素材、时长和计分规则不同，分数不可直接比较。本次只发布评测资料、重建和计分脚本，不包含识别软件、权重或逐句预测。

自有代码及原创评测资料按 [Apache-2.0](LICENSE) 发布，第三方视频和字幕遵循各自授权，详见 [来源及权利说明](NOTICE.md)。
