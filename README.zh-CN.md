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

Doge-SAGE 是可自托管的开源 QQ 群聊智能体。群友可以运行科学工具、查资料、接着玩。在 AstrBot 4.27 上，每条唤醒豆子的消息可以在同一对话里独立运行；各轮结果写回同一份会话历史。

## 系统架构

运行层连接消息的上下文、群级工具配置和共享会话历史。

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

**执行。** 每条进入智能体的消息都有独立的运行和停止回调，多条消息的推理和工具调用可以重叠。运行结束后，豆子按对话短暂加锁、读取最新历史，再合入本轮新增内容。[查看运行适配源码](doge-v5/plugins/doge_shared/parallel_agent.py)。

**能力。** 斜杠指令直接调用工具实现；智能体也能在群级配置允许的范围内选用、组合这些工具。[能力注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json)同时为帮助文档、别名归一和使用统计提供数据。

**状态与呈现。** 可选的[群聊上下文适配](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json)把稳定提示与本轮上下文分开，也区分「要不要答」和「怎么答」。工具画出的图可以先留在本轮，等智能体检查后再决定发哪一张；用户想直接看工具结果时仍可用指令。[插件架构](doge-v5/PLUGIN_ARCHITECTURE.md) · [结果规范](doge-v5/TRUTHFULNESS.md)。

### 执行示例：同一个群，两件事

一位群友发起可视化，另一位在画图时问了个简短的问题。短任务可以先完成；可视化结束后，豆子会将结果合入已更新的历史。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/shared-runs.zh-CN-dark.svg">
  <img src="assets/shared-runs.zh-CN.svg" width="760" alt="A 先启动，B 后启动但先写回；A 写回时保留 B 的结果。">
</picture>

并行任务可以从同一份已保存的历史开始。锁的作用范围是当前运行进程里的历史合并。

## 群聊工作台

| 可以先试 | 群里会得到什么 |
| --- | --- |
| `/math solve x^2-5*x+6=0 --var x` | 符号计算工具给出的结果，拿到输入就能独立核对。 |
| `/lab ising 2.269 240` | 有明确参数的科学可视化。换个温度，就能比较图样的变化。 |
| `/paper search <关键词>` | 来自实际检索工具的文献记录，可以顺着条目继续查证。 |
| `/lang tangut lookup <词>` | 来自词典的西夏文查询结果。词典查询、翻译和字形渲染是不同入口。 |
| `/lab life continue` | 从本群保存的棋盘继续演化，而不是每次都重新开局。 |

用指令直接获取工具输出，也可以用自然语言让豆子挑选工具、组合结果。

### 工作台的三种用法

**从问题到来源。** 检索论文，顺着记录查看出处，再用图或公式把结果带回群里。[科研工具](doge-v5/ACADEMIC.md) · [排版工具](doge-v5/TYPESET.md)。

**从直觉到可操控的例子。** 在[科学实验台](doge-v5/PLAYGROUND.md)里，边界、温度、频率都是可改的参数。计算和画图交给工具；智能体可以帮你选出值得并排比较的结果。

**从一次回答到共同活动。** 生命游戏保存本群的棋盘，下一个群友可以接着跑。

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

「几何形状用第一张，波长用刚改的那个」可能指两轮消息、两份产物。[研究笔记](docs/research.md)把识别任务对象和运行调度分开，对照聊天历史、平面产物索引和结构化来源记录。

[运行架构](doge-v5/ARCHITECTURE.md) · [结果规范](doge-v5/TRUTHFULNESS.md) · [研究海报原稿](https://www.runnelzhang.com/posters/doge-sage) · [存档矢量重绘版](assets/doge-sage-overview.svg)

## 仓库导航

- [参与开发](CONTRIBUTING.md) · [能力注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json) · [插件清单](doge-v5/plugin_manifest.json)
- [v5 运行环境](doge-v5/RUNTIME.md) · [架构及平台适配](doge-v5/ARCHITECTURE.md) · [第三方依赖](doge-v5/THIRD_PARTY.md)
- [项目沿革](doge-v5/LEGACY.md)：CQP、Mirai 和早期 AstrBot 实现保留在 `doge-v2` 至 `doge-v4`。

豆子以 [GPL-3.0](LICENSE) 开源。
