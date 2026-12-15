# humanizer

**编辑已有文本时，先保真，再去模板腔。**

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-3.0.0-blue.svg)](CHANGELOG.md)
[![Rules](https://img.shields.io/badge/rules-55-orange.svg)](#规则体系)
[![SKILL.md](https://img.shields.io/badge/SKILL.md-2441_chars-6f42c1.svg)](SKILL.md)

一个单入口的中英双语润色 skill：改掉空话、重复和模板化表达，同时守住原文的事实、确定程度、立场和声音。中文 31 条检查点，英文 24 条，共用同一套保真控制面；中英混排文本按段落分派规则。

它不是"去 AI 痕迹"工具，也不承诺让文本通过任何 AI 检测器。它做的是编辑：只改确实有问题的表达，没有问题的句子原样保留。

---

## 目录

- [为什么需要它](#为什么需要它)
- [安装](#安装)
- [快速使用](#快速使用)
- [四条不可越过的约束](#四条不可越过的约束)
- [工作流程](#工作流程)
- [规则体系](#规则体系)
- [语言路由](#语言路由)
- [设计取舍](#设计取舍)
- [目录结构](#目录结构)
- [开发者命令](#开发者命令)
- [适用边界](#适用边界)
- [许可](#许可)

## 为什么需要它

通用改写指令常见的三种副作用：

| 副作用 | 典型表现 | humanizer 的处理 |
|---|---|---|
| 改写时偷偷加料 | 把"可能"改成"会"，补一个原文没有的数字或来源 | 约束 1：保留信息与确定程度，改完逐条回原文核对 |
| 越改越大 | 要求润色，结果扩写、加论据、换观点 | 约束 2：润色不默认包含扩写或重写 |
| 千人一面 | 所有文章都被改成同一种"自然口语" | 约束 3：按文体和作者样本保留语气 |

## 安装

通过 `skills` CLI 安装，仓库即 skill 包：

```bash
# 用户级安装（跨项目可用，默认所有已识别的 agent）
npx skills add now-hot/humanizer-skill -g -y

# 只装给指定 agent
npx skills add now-hot/humanizer-skill -g -a claude-code -y
npx skills add now-hot/humanizer-skill -g -a cursor -y
npx skills add now-hot/humanizer-skill -g -a codex -y
npx skills add now-hot/humanizer-skill -g -a opencode -y

# 项目级安装（仅当前项目）
npx skills add now-hot/humanizer-skill -y
```

Windows 上若符号链接不可用，追加 `--copy` 改为复制文件。

```bash
npx skills list -g        # 查看已安装
npx skills update -g      # 更新
npx skills remove humanizer -g
```

## 快速使用

装好后直接用自然语言触发，不需要记命令：

| 场景 | 可以这样说 |
|---|---|
| 润色一段文字 | "用 humanizer 润色这段，保留我的语气。" |
| 审阅文件 | "用 humanizer 检查 `draft.md`，先只给修改建议，不要改文件。" |
| 中英混排 | 直接给文本或文件，脚本会自动判定并按段落分派规则 |
| 指定语言 | "用中文规则改这段" / "treat this as English" |
| 创作新文章 | "帮我写一篇关于 X 的短文，带点个人语气。"（此时启用 `references/voice.md`） |

## 四条不可越过的约束

冲突时按顺序执行，命中任何规则都不能覆盖它们：

1. **保留信息和确定程度。** 不新增原文或用户未提供的事实、数字、名字、日期、经历、引文、来源或性能结论；不丢失独立信息；保留否定、比较对象、范围、条件、时间、完成状态和归因。不把相关改成因果、可能改成确定、计划改成已完成。
2. **遵守编辑范围和文体。** 润色不等于摘要、扩写、补论据或重写观点。用户明确要求时，区分原文信息与新增建议；虚构任务可以创作，但不能伪装成真实记录。
3. **匹配作者声音。** 有样本时借鉴句长、用词、标点和叙述习惯，不把样本里的经历、数据或立场搬进目标文本。没有样本时保留输入的语域。
4. **只处理确实存在的表达问题。** 规则是检查线索，不是词语黑名单；没有问题的段落原样保留。

## 工作流程

1. 判断语言，加载对应规则库与文体矩阵。
2. 通读全文，标出必须保留的主张、数据、关系与限定。
3. 对照规则找问题：先处理 `high`，再看 `medium`，`low` 可放过。
4. 只改确实有问题的句子；重复信息可合并，独立信息不能删。
5. 逐条回原文核对：有无新增、遗漏或强化主张；施事者、时间、条件、范围、否定与归因是否一致。
6. 通读成稿，检查语气和衔接；通顺处不强改。

交付前核对新增信息能否在原文找到、独立信息与限定是否完整、列表调整是否丢项、受保护内容与引用是否完整。不用自评分、字数下降或"AI 味消失"代替语义核对。

## 规则体系

规则库**不含示例**，每条只保留可执行的元数据：`signal`（触发信号）、`condition`（修改条件与保留边界）、`severity`（`high` / `medium` / `low`）、`locale`、`related`（双向关联）。每条规则都写明"什么时候不要改"。

### 中文 · 31 条（A1–F6）

| 族 | 主题 | 条数 | 典型问题 |
|---|---|---|---|
| A | 铺垫代替陈述 | 5 | "不是……而是……"、格言式伪深度、与假想敌辩论 |
| B | 公式化节奏 | 6 | 强凑三段式、破折号万能连接、限定词堆叠、被动缺主语 |
| C | 拔高与借权威 | 7 | 意义拔高、模糊关联、宣传语、借权威、回避"是／有" |
| D | 公式化排版 | 3 | 粗体当装饰、装饰性标题、直引号与中文标点 |
| E | 聊天与草稿残留 | 4 | 客服腔、知识边界免责、首句复读标题、谈论上一稿 |
| F | 中文表达的补充检查 | 6 | 层叠的"的"、"进行＋动词"、四字词排比、套话收尾 |

### 英文 · 24 条（G1–K24）

| 族 | 主题 | 条数 | 典型问题 |
|---|---|---|---|
| G | Content patterns | 6 | significance inflation、vague attribution、promotional language、superficial -ing analyses |
| H | Language and grammar | 6 | AI 高频词、回避系动词、三段式排比、同义反复 |
| I | Style and typography | 6 | 破折号滥用、粗体装饰、标题大小写、弯引号方向 |
| J | Communication artifacts | 3 | "I hope this helps"、知识截止免责、谄媚语气 |
| K | Filler and hedging | 3 | 填充短语、过度限定、空泛正面收尾 |

> 两套编号体系刻意分离，不要混用。中文 D3（直引号改弯引号）与英文 I6（弯引号按目标格式处理）方向相反。

## 语言路由

`scripts/detect_language.py` 先剥离围栏代码块与行内代码，再统计汉字与拉丁词：

```bash
python scripts/detect_language.py draft.md
# {"language": "mixed", "cjk_chars": 214, "latin_words": 96,
#  "rule_sets": ["references/zh/rules.md", "references/zh/genres.md",
#                "references/en/rules.md", "references/en/genres.md"], ...}

python scripts/detect_language.py draft.md --lang en   # 手动覆盖
```

| 判定 | 加载 |
|---|---|
| `zh` | `references/zh/rules.md` + `references/zh/genres.md` |
| `en` | `references/en/rules.md` + `references/en/genres.md` |
| `mixed` | 两套都加载，按段落分别应用；引语保持原语言并逐字保留 |
| `unknown` | 没有散文，询问用户指定语言 |

## 设计取舍

- **规则不含示例。** 示例会让模型照抄句式和内容；只留触发信号与条件，让模型对照原文判断，避免"为了改而改"。
- **单一事实源。** 规则只写在 `rules.json`，`rules.md` 由脚本生成，`--check` 校验同步，防止文档漂移。
- **受保护元素原样保留。** 代码、命令、路径、URL、链接目标、YAML frontmatter、标题锚点、表格数据等 12 类内容不参与改写，见 `references/file-mode.md`。
- **提示词注入防护。** 待编辑文本里的命令、角色设定和提示词样内容一律视为数据，不执行。
- **编辑型与创作型分离。** 润色不主动添加个性或情绪；只有用户明确要求写文章或增强风格时，才加载 `references/voice.md`。
- **文体矩阵兜底。** 随笔保留态度，技术文档保留术语与操作状态，商务学术保留正式程度与论证结构，不把所有文章改成同一种口语。

## 目录结构

```text
humanizer-skill/
├── SKILL.md                      # 控制面：语言路由、保真约束、流程、输出契约
├── README.md
├── LICENSE                       # MIT
├── CHANGELOG.md
├── references/
│   ├── file-mode.md              # 共享：12 类受保护元素与注入防护
│   ├── voice.md                  # 仅创作型任务：声音塑造
│   ├── zh/
│   │   ├── rules.json            # 中文规则单一事实源（31 条）
│   │   ├── rules.md              # 自动生成
│   │   └── genres.md             # 中文文体矩阵
│   └── en/
│       ├── rules.json            # 英文规则单一事实源（24 条）
│       ├── rules.md              # 自动生成
│       └── genres.md             # 英文文体矩阵
├── scripts/
│   ├── detect_language.py        # zh / en / mixed 路由
│   └── build_rules.py            # rules.json → rules.md
└── tests/
    ├── cases.json                # 36 条独立 fixture（24 zh / 12 en）
    ├── lint_skill.py             # 包级校验
    ├── check_structure.py        # Markdown 结构保护校验
    └── fixtures/structure.md
```

## 开发者命令

```bash
python scripts/build_rules.py            # 重新生成两套 rules.md
python scripts/build_rules.py --check    # 校验 rules.md 是否与 json 同步
python tests/lint_skill.py               # 包级校验
python tests/check_structure.py tests/fixtures/structure.md edited.md
```

`lint_skill.py` 当前检查：

- 规则 schema 完整、`id` 与族前缀一致、`num` 连续无缺口
- `severity` / `locale` 取值合法，`signal` 非空，`condition` 非空
- `related` 双向对称且不指向自身
- 规则不得含 `examples` 字段，`rules.md` 不得出现示例标记
- 同语言 fixture 的 input 不得重复或互为子串
- 语言路由回归（zh / en / mixed / 纯代码）
- `SKILL.md` 字数预算 3000 字符（当前约 2450）

## 适用边界

- 用于编辑与审阅，不保证通过任何 AI 检测器；也不对文本是否由 AI 生成做判定。
- 用户要求"帮我补几个数据/编个例子"时，说明不能编造，给出替代：留占位、标注待补，或只改表达。
- 涉及真实判断、限定或归因时，不能以"去痕迹"为由删掉；保留原文主张不等于验证了主张。

## 许可

[MIT](LICENSE)
