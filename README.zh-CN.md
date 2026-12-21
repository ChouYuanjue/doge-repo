# 豆子 · Doge-SAGE

**不该让一次慢计算拖住整个群。**

Doge-SAGE 是可自托管的开源 QQ 群聊智能体。群友可以跑科学工具、查资料、一起玩，不必把所有请求排成一条队。在 AstrBot 4.27 上，每条唤醒豆子的消息可以在同一对话里开启独立运行；按顺序协调的是历史写回，而不是整个模型推理和工具调用过程。

[快速上手](#快速上手) · [指令](doge-v5/HELP.md) · [源码](doge-v5/plugins/doge_shared/parallel_agent.py) · [研究笔记](docs/research.md) · [English](README.md)

## 同一个群里，两件事怎么并行

一位群友刚发起一项耗时的可视化，另一位紧接着问了个简短的问题。短任务可以先完成。长任务结束时，豆子读取最新的历史，把本轮新增内容合进去，而不拿旧快照覆盖另一位群友已经完成的对话。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/shared-runs.zh-CN-dark.svg">
  <img src="assets/shared-runs.zh-CN.svg" width="760" alt="A 先启动，B 后启动但先写回；A 写回时保留 B 的结果。">
</picture>

图中是一次可能的执行顺序，不是测速结果。两个运行可以从同一份已保存的历史开始，正在运行的任务不必看见另一个任务尚未提交的内容。锁协调的是运行进程里的对话历史合并，不是把所有工具操作都锁起来。

## 不只是聊天，也是一张群里的工作台

不用换机器人，也不用让模型凭空算。群里可以查、算、画，还可以接着玩：

| 可以先试 | 群里会得到什么 |
| --- | --- |
| `/math solve x^2-5*x+6=0 --var x` | 符号计算工具给出的结果，拿到输入就能独立核对。 |
| `/lab ising 2.269 240` | 有明确参数的科学可视化。换个温度，就能比较图样的变化。 |
| `/paper search <关键词>` | 来自实际检索工具的文献记录，可以顺着条目继续查证。 |
| `/lang tangut lookup <词>` | 来自词典的西夏文查询结果。词典查询、翻译和字形渲染是不同入口。 |
| `/lab life continue` | 从本群保存的棋盘继续演化，而不是每次都重新开局。 |

知道要用什么工具时，直接输入指令拿结果。想让豆子挑工具或组合几项结果时，用自然语言说。两种入口走同一套实现，不需要为模型另写一份计算逻辑。

## 快速上手

Doge v5 面向 **AstrBot 4.27.x** 和 **Python 3.12**。请先准备已接通 QQ 官方或 NapCat/OneBot 的 [AstrBot 实例](https://docs.astrbot.app/)，将 `ASTRBOT_ROOT` 改成实际路径：

```bash
git clone https://github.com/ChouYuanjue/doge-repo.git
cd doge-repo

ASTRBOT_ROOT=/path/to/AstrBot
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --dry-run
```

确认默认插件清单后，安装插件并应用豆子的运行配置：

```bash
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --mode symlink --force
python3.12 doge-v5/tools/install_runtime_profile.py --runtime "$ASTRBOT_ROOT"
```

重载 AstrBot，在已接通的 QQ 群里发 **`/help`**。看到豆子的帮助卡片或文字回退结果，就完成了第一步。模型供应商、插件依赖、平台配置等细节见 [v5 部署指南](doge-v5/README.md)。

## 架构

**每条事件独立执行，共享一份历史。** [Doge Core](doge-v5/plugins/doge_core/main.py) 为 AstrBot 4.27 安装[并发运行适配](doge-v5/plugins/doge_shared/parallel_agent.py)。停止请求绑定到启动运行的那条事件。写回时，适配层沿用 AstrBot 原本准备保存的结果，再按对话短暂加锁，读取最新历史并合并本次运行的新增内容。普通追加和上游重写历史前缀分别处理。

**两种入口，一份能力契约。** [注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json)记录规范指令、别名、输入结构和可用范围，供生成式帮助、统一统计和智能体桥接共同使用。群里关掉一个模块时，直接指令和智能体调用遵守同一开关。

**上下文有边界，结果有选择。** 可选的[群聊上下文适配](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json)拆开稳定提示和本轮状态，并分别为「要不要答」和「怎么答」构造窗口。[工具桥接](doge-v5/PLUGIN_ARCHITECTURE.md)可以先暂存当轮生成的图，等智能体决定哪些值得发给群友。

## 研究方向

独立运行仍可能选错目标。「几何形状用第一张，波长用刚改的那个」可能指两轮消息、两份产物。现有架构为这项研究提供了真实场景，不必假设上一条消息就定义了整个任务。[研究笔记](docs/research.md)把运行调度与任务指代区分开，并列出聊天历史、平面产物索引和结构化来源记录的对照。这既是科学协作的问题，也是群聊创作和娱乐的问题。

[运行架构](doge-v5/ARCHITECTURE.md) · [结果规范](doge-v5/TRUTHFULNESS.md) · [研究海报原稿](https://www.runnelzhang.com/posters/doge-sage) · [存档矢量重绘版](assets/doge-sage-overview.svg)

## 仓库导航

- [参与开发](CONTRIBUTING.md) · [能力注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json) · [插件清单](doge-v5/plugin_manifest.json)
- [v5 运行环境](doge-v5/RUNTIME.md) · [架构及平台适配](doge-v5/ARCHITECTURE.md) · [第三方依赖](doge-v5/THIRD_PARTY.md)
- [项目沿革](doge-v5/LEGACY.md)：CQP、Mirai 和早期 AstrBot 实现保留在 `doge-v2` 至 `doge-v4`。

豆子以 [GPL-3.0](LICENSE) 开源。
