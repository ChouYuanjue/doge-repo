<p align="center"><img src="assets/doge-mark.svg" width="96" height="96" alt="豆子 Logo"></p>

<h1 align="center">豆子 Doge</h1>

<p align="center"><strong>把群聊变成工具型智能体的运行环境。</strong></p>

<p align="center">
  <a href="#快速上手">快速上手</a> ·
  <a href="doge-v5/HELP.md">指令参考</a> ·
  <a href="docs/research.md">研究</a> ·
  <a href="README.md">English</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-29453c?style=flat-square" alt="GPL-3.0"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/Python-3.12-29453c?style=flat-square" alt="Python 3.12"></a>
  <a href="doge-v5/RUNTIME.md"><img src="https://img.shields.io/badge/AstrBot-4.27.x-29453c?style=flat-square" alt="AstrBot 4.27.x"></a>
  <a href="doge-v5/ARCHITECTURE.md"><img src="https://img.shields.io/badge/QQ-Official%20%7C%20OneBot-29453c?style=flat-square" alt="QQ 官方与 OneBot"></a>
  <a href="https://github.com/ChouYuanjue/doge-repo/stargazers"><img src="https://img.shields.io/github/stars/ChouYuanjue/doge-repo?style=flat-square&color=29453c" alt="GitHub 星标"></a>
</p>

**当几个人共用一个智能体，谁来告诉它现在该接着做哪件事？** 在独立会话里，通常是人先选好工作区和任务，智能体再动手。一个群里却可以一边查资料、一边跑实验，还有人正聊着别的事。对话是入口，工作发生在工具里。

豆子是一个基于这个场景构建的开源 QQ 机器人。直接输斜杠指令，可以拿到工具的原始结果；用自然语言提问，可以由智能体选择和组合工具。两条入口复用同一套实现；帮助、使用统计和智能体的工具清单也来自同一份能力注册表。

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

```mermaid
flowchart LR
    Q["QQ 群聊"] --> C["直接指令"]
    Q --> A["智能体 · 工具选择与组合"]
    C --> D["领域插件"]
    A --> D
    R["能力注册表"] --> C
    R --> A
    R --> H["帮助与使用统计"]
    D --> P["文本、图表、图示与其他媒体"]
```

- **一套能力，两种入口。** 领域工具和注册表桥接复用直接指令的实现。群级模块开关同时作用于指令和智能体工具。
- **工具结果与模型表述分开。** 计算、检索和渲染交给实际实现；工具失败会明确返回，不用编造的数据填空。
- **生成和展示分开。** 智能体可以先检查多个结果，再挑有用的图发到群里；用户想看原始结果时也可以直接调用指令。
- **既是实验台，也是研究平台。** 科学可视化、语言查询和群聊游戏跑在同一套架构上。它们共同提供一个研究场景：多人共享一段对话时，智能体怎样把指令接到正确的对象上？

[插件架构](doge-v5/PLUGIN_ARCHITECTURE.md) · [结果规范](doge-v5/TRUTHFULNESS.md) · [研究问题与评估设计](docs/research.md)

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
