# SubSpeechBench 2.0

**原生硬字幕提取评测集** · 29 部视频 · 6 小时 9 分 · 4 种语言 · 8,442 条参考字幕

A multilingual benchmark for extracting burned-in subtitles from full videos. Compare text accuracy, missed cues, subtitle timing and throughput.

[📊 ModelScope 数据集](https://modelscope.cn/datasets/sssggghhh/SubSpeechBench) · [📖 完整报告](REPORT.md) · [📋 逐片结果](per_video.csv) · [🧱 原件重建指南](rebuild/README.md) · [📜 Apache 2.0](LICENSE)

**快速导航**　[总榜](#全量结果) · [分语种](#分语种成绩) · [数据分布](#数据分布) · [评分方法](#评分方法) · [运行评分](#运行评分)

## 全量结果

四个项目、五种配置均尝试处理同一组 29 部视频。SubSpeechFlow 是本团队自研方案，分别测试纯视觉和语音辅助（+ ASR）模式。

| 方案 | 整条正确率 ↑ | 丢失率 ↓ | 联合准确率 ↑ | RTF ↓ | 倍速 ↑ |
|---|---:|---:|---:|---:|---:|
| SubSpeechFlow + ASR | **90.77%** | **3.00%** | **88.34%** | 0.337 | 2.97× |
| SubSpeechFlow | 90.33% | **3.00%** | 87.82% | 0.313 | 3.20× |
| FlowOCR | 81.39% | 15.06% | 58.60% | **0.101** | **9.91×** |
| SubLift | 60.79% | 22.59% | 38.55% | 0.120 | 8.34× |
| WeSubtitle GPU | 14.91% | 75.88% | 2.67% | — | — |

整条正确率和丢失率按全部 8,442 条参考字幕统计。联合准确率按其中 6,698 条可评时间字幕统计，要求文字全对且起点、终点误差各不超过 100 毫秒。RTF 越低越快；WeSubtitle 有 10 部视频未产出，不报告完整批次速度。

### 字符质量与输出覆盖

| 方案 | 成功输出 | 字精确率 ↑ | 字召回率 ↑ | 时间戳达标率 ↑ |
|---|---:|---:|---:|---:|
| SubSpeechFlow + ASR | 29/29 | 92.74% | **97.10%** | **94.04%** |
| SubSpeechFlow | 29/29 | 92.72% | 97.07% | **94.04%** |
| FlowOCR | 29/29 | **93.90%** | 87.60% | 59.87% |
| SubLift | 29/29 | 84.79% | 52.91% | 44.48% |
| WeSubtitle GPU | 19/29 | 85.80% | 25.35% | 5.88% |

字精确率考察有效输出字符，不惩罚漏掉的字幕，需结合丢失率和字召回率阅读。

## 分语种成绩

每格依次为 **整条正确率 / 时间戳达标率 / 联合准确率**，三项均为百分比。时间戳容差为起点和终点各 ±100 毫秒。

| 方案 | 简中 | 繁中 | 英语 | 德语 | 韩语 |
|---|---:|---:|---:|---:|---:|
| SubSpeechFlow + ASR | 95.82 / 98.47 / 95.16 | 85.95 / 85.35 / 83.61 | 93.50 / 93.87 / 93.15 | 82.06 / 90.47 / 78.15 | 76.99 / 92.52 / 76.10 |
| SubSpeechFlow | 95.74 / 98.47 / 95.10 | 85.95 / 85.35 / 83.61 | 93.50 / 93.87 / 93.15 | 82.06 / 90.47 / 78.15 | 73.01 / 92.52 / 71.70 |
| FlowOCR | 90.48 / 84.62 / 83.79 | 33.73 / 24.18 / 23.90 | 89.91 / 72.79 / 70.99 | 81.59 / 0.10 / 0.10 | 85.30 / 77.44 / 71.43 |
| SubLift | 90.23 / 69.57 / 65.92 | 36.63 / 47.16 / 33.33 | 8.38 / 8.47 / 8.11 | 27.94 / 7.70 / 2.12 | 0.00 / 8.95 / 0.00 |
| WeSubtitle GPU | 0.00 / 0.00 / 0.00 | 90.12 / 12.64 / 12.27 | 0.00 / 0.00 / 0.00 | 24.77 / 24.64 / 4.33 | 0.00 / 0.00 / 0.00 |

每个单元格中的数字以百分比表示。各语种参考字幕数和样本限制见[报告](REPORT.md)。

### 时间戳分项

| 方案 | 起点达标 | 终点达标 | 两端达标 | 文字与时间联合达标 |
|---|---:|---:|---:|---:|
| SubSpeechFlow + ASR | 95.45% | 95.52% | 94.04% | 88.34% |
| SubSpeechFlow | 95.45% | 95.52% | 94.04% | 87.82% |
| FlowOCR | 64.45% | 65.48% | 59.87% | 58.60% |
| SubLift | 54.66% | 54.78% | 44.48% | 38.55% |
| WeSubtitle GPU | 5.88% | 29.77% | 5.88% | 2.67% |

## 数据分布

| 画面字幕语种 | 视频 | 输入时长 | 参考字幕 | 可评时间 | 多行字幕 |
|---|---:|---:|---:|---:|---:|
| 简体中文 | 8 | 2:47:02 | 4,854 | 3,263 | 0 |
| 繁体中文 | 4 | 0:37:54 | 1,103 | 1,092 | 0 |
| 英语 | 2 | 0:49:34 | 585 | 555 | 395 |
| 韩语 | 2 | 0:54:30 | 830 | 749 | 0 |
| 德语 | 13 | 1:00:00 | 1,070 | 1,039 | 668 |
| **合计** | **29** | **6:08:59** | **8,442** | **6,698** | **1,063** |

简繁中文分别统计，合计四种文字语言、五个统计组。德语视频来自同一系列，英语和韩语样本较少，解读分组结果时应结合样本规模。

素材为带原声的完整视频，画面字幕主要位于固定区域。台标、姓名条、路牌和背景文字来自原片；未添加水印、字幕或替换音轨。参考文本来自发行方或原数据集提供的独立字幕轨。

## 被测项目

| 项目 | 本次配置 |
|---|---|
| **SubSpeechFlow** | 本项目团队自研；纯视觉和语音辅助（+ ASR）模式。 |
| [FlowOCR](https://github.com/caca2331/FlowOCR) | 1.3.0，CUDA 推理；韩语采用对应识别模型。 |
| [SubLift](https://github.com/Hudea/SubLift) | 基于 [062ba279](https://github.com/Hudea/SubLift/commit/062ba279d410c60ac92a8af9e51eb3128ce7ce33) 的 CUDA 适配构建。29 份结果已保存，退出阶段出现 CUDA 异常。 |
| [WeSubtitle](https://github.com/wenet-e2e/wesubtitle) | GPU 适配配置，每三帧采样。有 10 部空裁剪失败，按空预测评分。 |

测试在 NVIDIA DGX Spark 上分时运行，各方案在批次内复用模型。成绩为本次适配的实测结果，不代表上游默认配置或官方成绩。详细运行参数与分段耗时见[报告](REPORT.md)和[速度表](speed.csv)。

## 评分方法

### 字幕配对与文字

- 时间 IoU 至少为 0.5 才能一对一匹配；先最大化匹配数，再最大化匹配对的 IoU 总和。
- 未配对参考段算丢失，未配对有效输出算额外段。预测和参考同时扣除同一组 12 个指定忽略区间。
- 文字做 Unicode NFKC 规范化与大小写折叠，只保留字母、数字。中文用 OpenCC tw2s 统一简繁和对应异体字，不做同音替换。标点、空格不计分，换行另评。

### 核心指标

| 指标 | 计算方式 |
|---|---|
| 整条正确率 | 配对且规范化文字完全相同的段数 ÷ 全部参考段数 |
| 丢失率 | 未配对参考段数 ÷ 全部参考段数 |
| 字精确率 / 召回率 | 正确字符数 ÷ 有效输出字符数 / 参考字符数 |
| 起点 / 终点达标 | 对应边界误差 ≤ 100 毫秒的参考段数 ÷ 全部可评时间段数 |
| 时间戳达标率 | 起点和终点误差都 ≤ 100 毫秒的参考段数 ÷ 可评时间段数 |
| 联合准确率 | 文字全对且两端达标的参考段数 ÷ 可评时间段数 |
| 对齐 CER | 逐段 Levenshtein 编辑距离总和 ÷ 参考字符数；漏段按删除计 |
| 全文 CER | 每部视频拼接预测与参考后求编辑距离总和 ÷ 参考字符数；额外输出计入 |

总体成绩按汇总计数后计算，不是逐部视频百分比的简单平均。多行字幕另评拼接文本与换行位置。更多边界规则和数据质量讨论见[详细报告](REPORT.md)，实现见[评分脚本](score.py)。

## 获取材料与运行评分

仓库不托管第三方原片或参考字幕正文。请先读[重建指南](rebuild/README.md)与[来源许可](NOTICE.md)，自行核对授权并取得材料。

~~~bash
python -m pip install opencc-python-reimplemented==0.1.7
python rebuild/rebuild25.py materials rebuilt
~~~

只将 rebuilt/inputs.jsonl 列出的原片交给被测工具，关闭外挂字幕自动加载。按视频 ID 保存 predictions/VIDEO_ID.jsonl，每行一个 JSON 对象，时间单位为秒，text 可包含换行。须覆盖完整 29 个视频 ID，无结果也保留空文件。

~~~bash
python score.py rebuilt predictions output.json
~~~

## English guide

SubSpeechBench 2.0 evaluates native burned-in subtitle extraction from full videos. It includes 29 videos, four languages, five script-language groups and 8,442 reference cues. We report exact-cue accuracy, missed cues, character precision and recall, timestamp accuracy (±100 ms), joint text-and-time accuracy, and runtime. Source media and subtitle tracks are not redistributed; users should verify licensing before obtaining and rebuilding materials.

## 许可

本项目维护者有权许可的原创代码与资料按 [Apache License 2.0](LICENSE) 发布。第三方视频及字幕遵循各自授权。2.0 原生视频与第一版受控合成测试的素材和评分规则不同，不应直接比较分数。
