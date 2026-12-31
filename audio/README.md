# Audio Hour v1 · 语音边界与文本对齐

[English version](README.en.md)

有些字幕先于说话出现，或在说完后继续停留。按画面时间切音频，即使文字全对，也可能切掉第一个音节或带入下一句。这个子集用来衡量导出的音频片段与文字是否对齐，帮助判断还要做多少校准和清洗，才能用作 ASR 等任务的训练样本。

## 从原版生成

准备 [SubSpeechBench 2.0](../rebuild/README.md) 的原件和 rebuilt 目录；使用 Python 3.11+、FFmpeg 和 ffprobe（核验环境 8.1）。从仓库根目录执行：

~~~bash
python audio/build.py rebuilt audio-hour
~~~

只读本地材料，不需要模型、网络或 API 密钥。输出目录须不存在，预留 5 GB。5 部按原文件复制，6 部按关键帧无重编码截取。脚本核对源 SHA-256、截取段首个关键帧、音视频起始差、时长和原字幕键。11 段总长 1:00:06.100，每段约 3:10–6:52，不拼接或变速。片尾按媒体包边界落点，容器时长与计划切点可相差数毫秒。

| 画面文字 / 原声 | 片段 | 有语音边界 | 双端证据较强 |
|---|---:|---:|---:|
| 简中 / 普通话 | 4 | 707 | 161 |
| 繁中 / 粤语 | 1 | 140 | 19 |
| 英语 | 1 | 36 | 4 |
| 德语 | 4 | 386 | 13 |
| 韩语 | 1 | 60 | 2 |
| 合计 | 11 | 1,329 | 199 |

## 标注方法与抽检

高精度对齐采用 GPT-6.3 Astra 上下文听辨，结合逐词对齐、语音活动检测、原始与预加重音频的能量变化、相邻句接缝复核及人工抽检。1,330 条中，Astra 给出 1,219 条可用建议，87 条未能确定，24 条未返回。分歧及缺失项结合复听和本地声学证据处理；1 条重说无法可靠分离，保留空值。

**据项目团队反馈，人工抽检 30 条，样本平均边界误差在 50 ms 以内。** 这是抽检结果，不是全量误差上限或逐条人工金标。未公布逐端误差分布。模型复听不同于人工抽检。1,329 条中 199 条双端均有较强证据，其余 1,130 条保留供复核和覆盖分析。较强证据通常要求多种方法估时接近、相应词位和声学变化支持，且无高风险标记；筛选偏向简中和易定位片段。

- [切片清单](segments.jsonl)：source_start_ms / source_end_ms 是原片裁切范围；clip_delta_ms 是封装音视频起始差，已在对齐时处理，**不要再次加减**。
- [时间标签](boundaries.jsonl)：video_id + cue 对应原版视频和字幕序号；全部时间单位为毫秒，零点为片段视频首帧。start_ms / end_ms 是画面，audio_start_ms / audio_end_ms 是语音。probe_start / probe_end 分别标记证据较强的单端，probe_pair 表示两端均符合。
- 本地 reference/all.jsonl 关联原文及全部 1,330 条画面参考；audio.jsonl 为有语音边界的 1,329 条；pairs.jsonl 为其中 199 条。三者有包含关系。timing_score 只用于画面。不要在推理时加载参考。

## 如何测量

只给工具输入 audio-hour/inputs.jsonl 指向的视频。按[原版预测格式](../README.md#运行评分)为每段生成 VIDEO_ID.jsonl，start/end 为**实际计划切音频的秒数**，text 为对应文本。失败时保留空文件。

~~~bash
python -m pip install opencc-python-reimplemented==0.1.7
python audio/score_audio.py audio-hour predictions audio-results.json
~~~

按语音区间而非画面区间做有序一对一匹配（IoU ≥ 0.5，优先匹配数再考虑 IoU 总和），再按掩码分组。起止和双端命中率分别使用绝对误差或两端最大绝对误差，阈值 100 / 200 ms。漏检计未命中；中位数、P90 仅统计匹配项。exact_and_both_100ms 要求规范化文本全对且双端均在 100 ms 内，分母含漏检。strong_start / strong_end 分别覆盖 423 / 342 个边界。建议同时报告全部候选和 199 条双端子集，不能只报后者。此项不惩罚额外段，需配合主榜误报与字精确率分析。

本子集不是训练许可或训练集质量认证。字幕可能有意译、方言转写、重叠说话、配音和省略。用于训练前仍需核对逐字转写、音质、授权和数据泄漏，不能把测试片段混入训练集。

**English.** Run the commands above from the kit root with the authorized 2.0 reconstruction. The 11 clips have 1,329 speech intervals, including 199 higher-evidence pairs. GPT-6.3 Astra listening, word alignment, voice activity, acoustic cues and manual spot checks informed these estimates. The team reports mean boundary error below 50 ms on 30 manually sampled items, not a corpus-wide guarantee. Measure whether text and actual audio cuts line up before considering ASR training; this is not a training license or a verbatim transcript certification.
