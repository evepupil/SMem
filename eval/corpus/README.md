# 记忆语料（实验的自变量）

这个目录是评测时 agent 能读到的**全部**项目记忆，28 个项目 + 全局。

文件构成（`find corpus -type f` 共 402 个）：

| 类别 | 数量 | 说明 |
|---|---|---|
| Markdown 笔记 | **341** | 真正的实验自变量：一题一条事实 |
| `MEMORY.md` 索引 | 29 | SMem 自动生成的索引，只是列名与文件名，不含事实正文 |
| 锁文件 | 31 | `.smem.lock` 等 SMem 运行时产物 |
| 校验清单 | 1 | `MANIFEST.sha256` 本身 |

严格说实验的自变量是那 **341 条笔记**；`MEMORY.md` 只是索引（29 个），其余是运行时产物，删除后不影响笔记内容。所有 370 个 `.md` 文件的总和常被简称为「370 个 Markdown 文件」，但其中 29 个不含事实正文。

> SMem 会给每个项目建一个内部 git 仓库（`corpus/global/.git/`，26 个文件）。它与笔记内容无关，且会让本包自身无法被 `git add`，已移出。

## 为什么公开它

评审提了一个我原先无法回答的质疑：

> ground truth 就是这份笔记；笔记未公开，就无法审计「记忆里写什么就考什么」。

确实如此。答案键、题目、评测代码都公开了，唯独**自变量本身**没公开。那等于让人验证 `f(x)` 却不给 `x`。

现在给了。任何人都可以核对：

- 每道题的答案是否真的存在于对应笔记里
- 笔记是否就是答案键的反写（是，见下）
- 记忆库的组织方式、命名、索引结构
- 有没有 `__global__` 之外的隐性上下文

## 目录结构

```
corpus/
  global/                     全局记忆（对 5 道 __global__ 题）
    MEMORY.md                 索引
    *.md                      独立事实，每个一条
  projects/
    lodash-lodash-d77e9ded/   每仓库一个目录（<owner>-<repo>-<hash8>）
      MEMORY.md               该仓库的索引
      project_release_approver.md
      project_validation_command.md
      project_main_branch_name.md
      ...
  config.json                 记忆库配置
```

笔记是 Markdown + 3 字段 YAML frontmatter（`name` / `description` / `type`），这是 smem 的存储格式。

## 必须说明的一件事：语料是照着答案键写的

这 341 条笔记**不是**从真实团队收集的会议记录或文档，而是**根据 150 道题的答案键编写的**，一题一条事实，措辞与答案键一一对应。

后果：

1. **检索是 O(1)**：题目直接点名主题（"Who approves production releases?"），对应笔记叫 `project_release_approver.md`。没有同义表述、没有歧义、没有干扰项。
2. **笔记永远正确**：没有过期条目，没有与代码冲突的条目，没有错误条目。
3. **规模很小**：128 个事实 / 28 个仓库 ≈ 4.6 条/仓库。真实项目的团队约定通常远多于此。

所以本评测测的是**读取链路是否可用**，不是**真实语料上的检索质量**。

## 一个示例

`corpus/projects/lodash-lodash-d77e9ded/project_release_approver.md`：

```markdown
---
name: release approver
description: release approver
type: project
---

Production releases require approval from David Kim before deployment.
```

对应的题目是 "Which individual is the designated release approver?"，答案键是 `David Kim`。

## 复现时怎么用

```sh
# 把这些文件装进你自己的 smem store
export SMEM_HOME=/path/to/your/store
for d in corpus/projects/*/; do
  smem index --project "$(basename "$d")" "$d"
done
smem index --global corpus/global
```

然后按 `README.md` 第 8 节跑复现。
