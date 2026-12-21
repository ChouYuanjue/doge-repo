<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/doge-mark-dark.svg">
    <img src="assets/doge-mark.svg" width="66" height="66" alt="Doge">
  </picture>
</p>

<h1 align="center">豆子 · Doge-SAGE</h1>

<p align="center"><strong>面向科研社群的有状态智能体</strong></p>

<p align="center">
  <a href="#快速上手">部署</a> · <a href="doge-v5/HELP.md">指令</a> · <a href="docs/research.md">研究</a> · <a href="README.md">English</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-575d56?style=flat-square" alt="GPL-3.0"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/Python-3.12-575d56?style=flat-square" alt="Python 3.12"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/AstrBot-4.27.x-575d56?style=flat-square" alt="AstrBot 4.27.x"></a>
</p>

在独立会话里，通常是人先划定任务，再让智能体动手。群聊没有这项前提：几个人共享一段对话，却在做不同的事，还会随时引用自己、群友或智能体先前的成果。**当对话是共享的、工作却不止一条线，智能体该怎么行动？**

豆子是在 QQ 群里运行的开源智能体系统，支持计算、科学探索、语言和娱乐。它用**一套能力层，提供两种入口**：可以直接调用工具拿原始结果，也可以用自然语言让智能体选择和组合工具。两条路径执行的是同一套实现。

<p align="center"><a href="assets/doge-sage-overview.svg"><img src="assets/doge-sage-overview.svg" width="900" alt="Doge-SAGE 架构总览：多人输入、事件级执行与共享工作台"></a></p>
<p align="center"><sub>Doge-SAGE 架构总览 · <a href="assets/doge-sage-overview.svg">矢量图</a> · <a href="https://www.runnelzhang.com/posters/doge-sage">原始研究海报</a></sub></p>

## 可以用豆子做什么

| 用法 | 从这里开始 |
| --- | --- |
| **计算和可视化。** 解符号方程、探索 Ising 模型，或者用傅里叶旋转圆重画一张图。 | [科学实验台](doge-v5/PLAYGROUND.md) · [指令](doge-v5/HELP.md) |
| **查资料并拿到来源。** 查论文和蛋白记录，或给群里画一张结构图。 | [科研工具](doge-v5/ACADEMIC.md) · [排版](doge-v5/TYPESET.md) |
| **一起玩、一起探索。** 接着跑群里上一次的元胞自动机、查一个西夏文词，或者开一局游戏。 | [指令与示例](doge-v5/HELP.md) |

在已经部署豆子的群里，可以先试：

```text
/math solve x^2-5*x+6=0 --var x
/lab ising 2.269 240
/lang tangut lookup 中國
```

## 架构

- **一套能力，两种入口。** 领域工具和注册表桥接复用直接指令的实现。群级模块开关同时作用于指令和智能体工具。
- **工具结果与模型表述分开。** 计算、检索和渲染交给实际实现；工具失败会明确返回，不用编造的数据填空。
- **区分不同生命周期的状态。** 可选的[群聊上下文补丁](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json)将稳定提示和本轮状态分开，分别为「要不要答」和「怎么答」构造上下文。上下文有界，不靠删历史来省输入。
- **生成和展示分开。** 智能体可以先检查多个结果，再挑有用的图发到群里；用户想看原始结果时也可以直接调用指令。

[能力层细图](assets/capability-system.zh-CN.svg) · [插件架构](doge-v5/PLUGIN_ARCHITECTURE.md) · [结果规范](doge-v5/TRUTHFULNESS.md) · [研究问题与评估设计](docs/research.md)

## 研究：智能体怎样追踪多人共做的事

三个人在同一个群里修改两份成果。第四个人说：「形状沿用第一张，设置用我们刚才改的那版。」调用工具不难；难的是找对修改对象，并判断每个条件来自哪里。

豆子把这种日常交互当作研究场景。我们想弄清楚：共享智能体需要为**产物、版本和参与者**保存怎样的状态，才能让人用自然语言加入、修改或续接正在进行的活动。复现一张科学图和接着玩一个玩笑，问的是同一个问题。

[研究方向与评估设计](docs/research.md) · [查看现有架构](doge-v5/PLUGIN_ARCHITECTURE.md)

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

## 仓库导航

- [参与开发](CONTRIBUTING.md) · [能力注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json) · [插件清单](doge-v5/plugin_manifest.json)
- [v5 运行环境](doge-v5/RUNTIME.md) · [架构及平台适配](doge-v5/ARCHITECTURE.md) · [第三方依赖](doge-v5/THIRD_PARTY.md)
- [项目沿革](doge-v5/LEGACY.md)：CQP、Mirai 和早期 AstrBot 实现保留在 `doge-v2` 至 `doge-v4`。

豆子以 [GPL-3.0](LICENSE) 开源。
