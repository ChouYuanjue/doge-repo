<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/doge-mark-dark.svg">
    <img src="assets/doge-mark.svg" width="74" height="74" alt="Doge-SAGE">
  </picture>
</p>

<h1 align="center">豆子 · Doge-SAGE</h1>

<p align="center"><strong>面向科学社群的有状态智能体</strong></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-53635e?style=flat-square" alt="GPL-3.0"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/Python-3.12-53635e?style=flat-square" alt="Python 3.12"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/AstrBot-4.27.x-53635e?style=flat-square" alt="AstrBot 4.27.x"></a>
  <a href="doge-v5/ARCHITECTURE.md"><img src="https://img.shields.io/badge/QQ-Official%20%7C%20OneBot-53635e?style=flat-square" alt="QQ Official and OneBot"></a>
</p>

<p align="center">
  <a href="#系统架构">架构</a> · <a href="#快速上手">部署</a> · <a href="doge-v5/HELP.md">指令</a> · <a href="docs/research.md">研究</a> · <a href="README.md">English</a>
</p>

**不该让一次慢计算拖住整个群。**

Doge-SAGE 是可自托管的开源 QQ 群聊智能体。群友可以跑科学工具、查资料、一起玩，不必把所有请求排成一条队。在 AstrBot 4.27 上，每条唤醒豆子的消息可以在同一对话里开启独立运行；按顺序协调的是历史写回，而不是整个模型推理和工具调用过程。

## 系统架构

架构把三件事分开：**谁在请求、允许跑哪些工具、最后写回什么。** 同一段群聊里可以有共同的历史，却不必让所有消息共用一次运行。

```mermaid
flowchart TB
    G["QQ 官方 / OneBot"] --> M["同一群聊中的消息"]
    subgraph Runtime["Doge-SAGE 运行层"]
      direction LR
      C["指令入口"] --> T["共享领域实现"]
      E["智能体事件"] --> X["按事件组装上下文"] --> A["独立运行"]
      A <-->|"工具 / 结果"| T
      A --> D["本轮新增记录"] --> K["合并最新历史"]
    end
    M --> C
    M --> E
    subgraph Shared["状态与能力"]
      direction LR
      H[("共享对话历史")]
      R["群级能力配置"]
    end
    H --> X
    K --> H
    R --> T
    T --> P["结果呈现"]
    A --> P
    T --- W["计算 · 检索 · 渲染 · 游戏"]
```

**执行。** 每条进入智能体的消息有自己的运行和停止回调。同一会话内，不同事件的推理和工具调用可以重叠。运行结束后，豆子按对话短暂加锁，读取最新历史，将本轮新增内容合入。一个短请求不必仅仅因为来自同一个群，就等前一个耗时任务跑完。[查看运行适配源码](doge-v5/plugins/doge_shared/parallel_agent.py)。

**能力。** 斜杠指令绕过模型；自然语言入口允许智能体选择、组合工具。两条路径复用同一套领域实现，也受同一群级模块配置约束。[能力注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json)同时生成公开帮助、归一指令别名和使用统计，不必为界面和智能体分别维护功能表。

**状态与呈现。** 可选的[群聊上下文适配](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json)把稳定提示与本轮上下文分开，也区分「要不要答」和「怎么答」。工具画出的图可以先留在本轮，等智能体检查后再决定发哪一张；用户想直接看工具结果时仍可用指令。[插件架构](doge-v5/PLUGIN_ARCHITECTURE.md) · [结果规范](doge-v5/TRUTHFULNESS.md)。

### 执行示例：同一个群，两件事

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

### 工作台的三种用法

**从问题到来源。** 先检索论文，顺着记录查看出处，再用结构图或公式排版把结果带回群里。[科研工具](doge-v5/ACADEMIC.md)和[排版工具](doge-v5/TYPESET.md)与其他领域用的是同一套入口。

**从直觉到可操控的例子。** 在[科学实验台](doge-v5/PLAYGROUND.md)里，边界、温度、频率都是可改的参数。计算和画图交给工具；智能体可以帮你选出值得并排比较的结果。

**从一次回答到共同活动。** 生命游戏保存本群的棋盘，下个人可以继续跑；语言工具能查词典、看字形，游戏也有明确指令。群聊因此是项目长期运行的环境，不是给某个基准披了一层聊天界面。

## 快速上手

Doge v5 面向 **AstrBot 4.27.x** 和 **Python 3.12**。请先准备已接通 QQ 官方或 NapCat/OneBot 的 [AstrBot 实例](https://docs.astrbot.app/)，将 `ASTRBOT_ROOT` 改成实际路径：

```bash
git clone https://github.com/ChouYuanjue/doge-repo.git
cd doge-repo

ASTRBOT_ROOT=/path/to/AstrBot
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --dry-run
```

<details>
<summary>插件安装、运行配置和首次验证</summary>

确认默认插件清单后，安装插件并应用豆子的运行配置：

```bash
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --mode symlink --force
python3.12 doge-v5/tools/install_runtime_profile.py --runtime "$ASTRBOT_ROOT"
```

重载 AstrBot，在已接通的 QQ 群里发 **`/help`**。看到豆子的帮助卡片或文字回退结果，就完成了第一步。模型供应商、插件依赖、平台配置等细节见 [v5 部署指南](doge-v5/README.md)。

</details>

## 研究方向

独立运行仍可能选错目标。「几何形状用第一张，波长用刚改的那个」可能指两轮消息、两份产物。现有架构为这项研究提供了真实场景，不必假设上一条消息就定义了整个任务。[研究笔记](docs/research.md)把运行调度与任务指代区分开，并列出聊天历史、平面产物索引和结构化来源记录的对照。这既是科学协作的问题，也是群聊创作和娱乐的问题。

[运行架构](doge-v5/ARCHITECTURE.md) · [结果规范](doge-v5/TRUTHFULNESS.md) · [研究海报原稿](https://www.runnelzhang.com/posters/doge-sage) · [存档矢量重绘版](assets/doge-sage-overview.svg)

## 仓库导航

- [参与开发](CONTRIBUTING.md) · [能力注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json) · [插件清单](doge-v5/plugin_manifest.json)
- [v5 运行环境](doge-v5/RUNTIME.md) · [架构及平台适配](doge-v5/ARCHITECTURE.md) · [第三方依赖](doge-v5/THIRD_PARTY.md)
- [项目沿革](doge-v5/LEGACY.md)：CQP、Mirai 和早期 AstrBot 实现保留在 `doge-v2` 至 `doge-v4`。

豆子以 [GPL-3.0](LICENSE) 开源。
