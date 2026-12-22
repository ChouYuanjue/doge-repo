<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wordmark-dark.svg">
    <img src="assets/wordmark.svg" width="362" alt="Doge-SAGE">
  </picture>
</p>

<p align="center"><strong>豆子 · 面向科学社群的有状态智能体</strong></p>

<p align="center">
  <a href="docs/research.md"><strong>研究问题</strong></a> &nbsp;·&nbsp; <a href="https://www.runnelzhang.com/posters/doge-sage">海报</a> &nbsp;·&nbsp; <a href="#系统架构">架构</a> &nbsp;·&nbsp; <a href="doge-v5/HELP.md">指令集</a> &nbsp;·&nbsp; <a href="#快速上手">部署</a> &nbsp;·&nbsp; <a href="README.md">English</a>
</p>

<p align="center">
  <a href="doge-v5/README.md"><img alt="Doge v5" src="https://img.shields.io/badge/Doge-v5-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="doge-v5/RUNTIME.md"><img alt="AstrBot 4.27.x" src="https://img.shields.io/badge/AstrBot-4.27.x-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="doge-v5/RUNTIME.md"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="doge-v5/ARCHITECTURE.md"><img alt="QQ Official | OneBot" src="https://img.shields.io/badge/QQ-Official%20%7C%20OneBot-107461?style=flat-square&amp;labelColor=263a54"></a>
  <a href="LICENSE"><img alt="License GPL-3.0" src="https://img.shields.io/badge/License-GPL--3.0-107461?style=flat-square&amp;labelColor=263a54"></a>
</p>

**一个群聊智能体，怎样分清“我的”和“我们的”？** 两个人先后说“画我的”，指的是两张不同的图。换成一句“接着跑”，要继续的却可能是另一位群友刚刚开始的模拟。

Doge-SAGE（豆子）是可自托管的 **QQ 群聊智能体**。它让交错的请求独立执行，按发言人或会话选取输入，再把完成的各轮记录合入同一段对话历史。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture.zh-CN-dark.svg">
  <img src="assets/architecture.zh-CN.svg" width="100%" alt="两位群友都要求重画自己的图。豆子分别选取两人的素材，并行绘制傅里叶轨迹。Bob 先完成，Alice 这一轮随后合入更新后的历史。">
</picture>

*图 1　同一段对话里的两次绘图请求。* 两人说了相同的话，豆子却要选取不同的输入。B 先完成，A 随后把本轮记录追加到已经包含 B 的历史中。

## 系统架构

群聊把消息排成一列，里面的事情却各有归属，进度也不相同。豆子分别处理三个问题：这句话指向哪个对象，哪些任务可以同时做，结果什么时候写进对话历史。

### 画的是谁的图？

Alice 上传一张画，Bob 紧接着发了另一张。两人都发了 `/fourier image 64 160`。如果只找群里最新的图片，两次画出来的都会是 Bob 的图。

豆子的[素材解析器](doge-v5/plugins/doge_shared/materials.py)先看当前消息的附件，再看明确引用的附件，最后才回到**同一会话**里找**同一位发言人**最近发过的素材。默认缓存窗口为五分钟。想改画别人的图，直接引用那张图片即可。选好素材后，[傅里叶绘图器](doge-v5/plugins/doge_playground/fourier.py)用一组旋转向量描出轮廓。

### 哪个请求可以先完成？

给整段会话加锁，一句简短的提问也要等画图结束。如果让每一轮直接覆盖整份记录，晚回来的图又可能抹掉刚才的答案。豆子把两件事分开：任务可以并行执行，同一段对话的历史依次写入。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/shared-runs.zh-CN-dark.svg">
  <img src="assets/shared-runs.zh-CN.svg" width="760" alt="A 先开始，B 后开始却先提交。A 写回时，将本轮记录追加到已经包含 B 的历史中。">
</picture>

**读取。** 在 [AstrBot 原生运行器](doge-v5/ARCHITECTURE.md)中，每次唤醒都有起始历史、当前消息和独立的停止回调。Alice 和 Bob 可以同时读到 `H₀`。即便起始历史相同，交给两次工具调用的图片也各不相同。

**执行。** 推理和工具调用可以交错进行。可选的[群聊上下文适配](doge-v5/patches/astrbot_plugin_group_chat_plus/manifest.json)把“什么时候接话”和“具体怎么回答”分开处理。豆子可以根据这次发言的人和内容组织回答，同时保留跨轮稳定的[人格设定](doge-v5/PERSONA.md)。

**写回。** [历史写入逻辑](doge-v5/plugins/doge_shared/parallel_agent.py)在进程内按对话短暂加锁，重新读取最新历史。常规追加时，豆子去掉本轮开始时已有的前缀，只合入新增记录。假设 Bob 先完成，Alice 这一轮原本要写的是 `H₀ + A`，实际保存的是 `H₀ + B + A`。[合并规则](docs/research.md#history-at-commit-time)还处理重复尾段和上下文压缩。

### 一轮结束后，留下什么？

| 状态 | 作用范围 | 下一位群友能做什么 |
| --- | --- | --- |
| [近期素材](doge-v5/plugins/doge_shared/materials.py) | 发送者 × 会话 × 素材类型 | 别人刚发完图片，依然可以取回自己发的那张。 |
| [对话历史](doge-v5/plugins/doge_shared/parallel_agent.py) | 当前对话 | 两条回复到齐后，追问两次绘图的差异。 |
| [生命游戏棋盘](doge-v5/plugins/doge_shared/life_state.py) | 平台会话 | 载入格点、代数、规则与边界，从上次停下的位置继续。 |
| [媒体素材](doge-v5/plugins/doge_shared/agent_bridge.py) | 当前事件 | 看到豆子挑出来的动图。工具内部的临时素材编号随事件结束而失效。 |
| [模块配置](doge-v5/plugins/doge_shared/module_control.py) | 当前群 | 发指令或用自然语言时，使用同一批已开启的模块。 |

如果把发言人从 Alice 换成 Bob，默认选取的图片就会变。换人接手生命游戏，棋盘却要保持不变。每个工具根据自己的用途决定保留谁的状态。

### 自然语言和指令共用一套实现

Doge v5 默认启用 **[29 个插件](doge-v5/plugin_manifest.json)**。[指令集](doge-v5/HELP.md)收录八类共 **283 条指令**，从文献检索、数学计算到点歌和游戏。

想比较几组结果，可以直接问豆子。想让群友复现某一次计算，就把带参数的指令发出来。豆子为常用操作提供专用工具，其他已注册指令可通过 `doge_capability` 解析成标准路径，检查群内模块开关，再交给对应插件处理。[能力注册表](doge-v5/plugins/doge_shared/resources/capability_registry.json)还给帮助文档、别名解析和使用统计提供数据。

智能体可以先收集多次调用产生的图片，再用 `doge_present` 挑选要发到群里的结果。直接发指令则能拿到插件原始输出。[消息呈现层](doge-v5/plugins/doge_shared/presentation.py)在 QQ 官方接口上使用 Markdown 和原生上传，在 NapCat/OneBot 上可用原生消息、提及和合并转发。

## 共享状态实例：滑翔机接力

**两棒接力，能把滑翔机送回原位吗？** 在康威生命游戏里，滑翔机每过 4 代就沿对角线移动一格。让 41 × 41 棋盘的上下、左右两边分别相接，它走完一圈正好需要 164 代。

| 群友 | 在群里问豆子 | 直接发指令 |
| --- | --- | --- |
| Alice | 在 41 × 41 的环形棋盘上跑 76 代滑翔机，发个动图。 | `/lab life glider 76 B3/S23 wrap 41` |
| Bob | 每 4 代走一格，棋盘边长 41，走完 76 代还差几代能绕完一圈？ | `/math simplify 4*41-76` |
| Carol | 接着群里这盘生命游戏再跑 88 代。 | `/lab life continue 88` |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/relay.zh-CN-dark.svg">
  <img src="assets/relay.zh-CN.svg" width="100%" alt="Alice 和 Bob 从同一段对话出发。Bob 的计算先写入历史，Alice 随后合入本轮记录。模拟器保存第 76 代棋盘，Carol 再推进 88 代。">
</picture>

想看并发，让前两位群友分别 @豆子，在第一条回复到来前把两个问题都发出去。两条消息各自给足了计算条件。第三位要等第一段棋盘保存好再接手。想直接玩一轮，用单独的群聊会话，按顺序发送右栏指令。开新局会替换当前会话的旧棋盘。

每一棒结束后发 `/lab life status`，再对照两段动图。第 **76** 代，滑翔机到了棋盘右下角；第 **164** 代，它回到正中央。两次都是 5 个活细胞，只有棋盘能告诉你它到底回家了没有。

**最后一棒，两个人一起接。** 重新跑到第 76 代，让两位群友同时发 `/lab life continue 40` 和 `/lab life continue 48`。豆子会接着同一张棋盘依次推进两次，最终到达第 164 代。别的群仍然可以同时跑自己的模拟。[原接力的本地回放](doge-v5/examples/glider_relay.py)

## 群里的日常

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/plates-dark.png">
  <img src="assets/plates.png" width="100%" alt="豆子绘制的方板节线、洛伦兹吸引子和黄金角叶序。">
</picture>

*图 2　来自[科学游乐场](doge-v5/PLAYGROUND.md)的三组图样。* 从左到右依次为 `/lab chladni 7 3`、`/lab attractor lorenz` 和 `/lab phyllotaxis 137.507764 1000`。把最后一张图的角度改成 135°，一千颗种子就会排成八条射线。

**让豆子画自己的名字。** 发 `/fourier text 豆`，看一组旋转的圆描出“豆”字。再用 `/fourier mode separate` 切换模式，看看各条轮廓分别绘制时有什么不同。

**猜哪张图温度高。** 分别运行 `/lab ising 1.5 240` 和 `/lab ising 3.5 240`。把两张图发给群友，先让大家猜，再公布参数。最后试试 `/lab ising 2.269 240`，看磁畴的大小有什么变化。[科学游乐场](doge-v5/PLAYGROUND.md)

**一起读篇论文。** 用 `/paper search cellular automata` 找到论文，选一条记录，让豆子结合原文解释其中一个结果。把讨论里的公式排成卡片，留给后来进群的人。[学术检索](doge-v5/ACADEMIC.md) · [图文排版](doge-v5/TYPESET.md)

**给群里点首歌。** 用 `/music 月光` 找歌，再用 `/music play 1` 点第一首。

**开一桌 24 点。** 发 `/game 24 new` 出题，群友用 `/game 24 <表达式>` 交答案，揭晓前可以先比较解法。想看答案时发 `/game 24 reveal`。群主或管理员可以用 `/admin modules off games` 暂停游戏，用 `/admin modules on games` 恢复。

## 快速上手

自托管建议使用 **Python 3.12** 和独立的 [AstrBot 4.27.x 实例](https://docs.astrbot.app/)。先启动一次，让 AstrBot 初始化配置与数据库。接入 QQ 官方接口或 NapCat/OneBot，为自然语言对话配置支持工具调用的模型。应用运行配置前先停止 AstrBot。

克隆仓库，初始化固定版本的依赖，并预览默认插件：

```bash
git clone https://github.com/ChouYuanjue/doge-repo.git
cd doge-repo
git submodule update --init --recursive
ASTRBOT_ROOT=/path/to/AstrBot
python3.12 doge-v5/tools/materialize_plugins.py \
  --dest "$ASTRBOT_ROOT/data/plugins" --profile default --dry-run
```

在 AstrBot 环境中安装[插件依赖](doge-v5/README.md)。滑翔机接力用到 NumPy、Pillow 和 SymPy。安装脚本会把插件链接到当前仓库，安装外部适配，更新人格、配置和数据库。安装后请保留仓库目录。

```bash
python3.12 doge-v5/tools/install_runtime_profile.py --runtime "$ASTRBOT_ROOT"
```

重启 AstrBot，在群里发 `/help`，再发 `/help lab life`。喜欢纯文字可用 `/help style text`。找不到指令时，先检查 `/admin modules list` 和[插件清单](doge-v5/plugin_manifest.json)。平台细节见[运行环境](doge-v5/RUNTIME.md)和[第三方组件](doge-v5/THIRD_PARTY.md)。

## 研究问题

**一张新图，能从两位群友那里分别继承参数吗？** Alice 画出第一张双缝衍射图，Bob 又改了缝距、缝宽和波长。Carol 想知道：“如果只改波长，条纹会怎么变？”

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diffraction-dark.svg">
  <img src="assets/diffraction.svg" width="100%" alt="三幅归一化光强曲线。Carol 的图沿用 Alice 的缝距和缝宽，波长取自 Bob。">
</picture>

*图 3　双缝衍射。* 三张图的角度范围相同（−0.7 至 0.7 弧度）。绿色标出继承的参数。对比 D1 和 D3，波长增加后，中央附近的亮纹间距变大了。

| 群友 | 指令 | 结果 |
| --- | --- | --- |
| Alice | `/lab diffraction 4 1 0.5` | D1：缝距 4，缝宽 1 |
| Bob | `/lab diffraction 6 2 0.7` | D2：波长 0.7 |
| Carol | `/lab diffraction mix D1 D2` | D3：缝距 4，缝宽 1，波长 0.7 |

用 `/lab diffraction list` 查看当前会话最近 20 张图的实际图号。新图会注明参数来源，并附上可在其他群复现的完整指令。[参数如何追溯](docs/research.md#from-one-board-to-two-sources)

豆子从 2019 年起就活跃在中文数学社群。[项目历史](doge-v5/LEGACY.md)保留了 CQP、Mirai 和 AstrBot 几代实现，当前开发主线是 [Doge v5](doge-v5/README.md)。

## 参与开发

增加一项能力时，可以从[插件设计](doge-v5/PLUGIN_ARCHITECTURE.md)和[结果规范](doge-v5/TRUTHFULNESS.md)读起。在注册表里写清输入，说明哪些状态需要跨轮保存，再附一条其他群也能复现的指令。参见[贡献指南](CONTRIBUTING.md)和 [GPL-3.0 许可证](LICENSE)。
