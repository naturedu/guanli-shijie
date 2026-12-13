# 《管理世界》投稿与模拟外审

一个面向中文经管论文的非官方 Codex 技能。给它一段摘要、一篇案例稿或一封退修信，它会围绕稿件中的具体主张，结合作者经历和同刊研究，指出最值得先改的一处，给出补证办法和能直接使用的文字。

[下载技能包](https://github.com/naturedu/guanli-shijie/releases/latest/download/guanli-shijie.zip) · [下载离线检索页](https://github.com/naturedu/guanli-shijie/releases/latest/download/guanli-shijie-index.html) · [查看三份模拟审稿示范](references/rehearsals.md)

## 用一句话开始

> 请用 $guanli-shijie 读这篇稿子。结合《管理世界》送审经验和相近论文，先给模拟初审判断，再从组织治理和政策识别两个角度追问。请标出具体段落或表号，给出补证方案，最后改写证据最弱的一句。

## 一次模拟审稿

假设摘要写着“转介登记增加了 30%，证明防治成效显著提升”。作者只有发送端的汇总表，系统当月又开放了历史补录。

| 用什么材料 | 能帮作者发现什么 |
|---|---|
| [投稿与退修经历](references/author-cases.md) | 有作者在退修后仍收到退稿。把问题放回跨机构合作中，追问接收方究竟何时承担起后续责任。 |
| [同刊研究](data/papers.csv) | 选读 18 追踪基层档案与服务实践，选读 36 比较不同层级机构的利用变化。两者提示作者区分发送记录、接收记录与实际服务。 |
| [年度致谢姓名](data/acknowledgements-2025.csv) | 焦长权、王震两个姓名见于致谢转录表，也分别见于上述论文署名。这可以帮助定位作品，无法推断任何具体稿件的评审人。 |
| [案例取证](references/case-study.md) | 比较实际发生日和录入日，将同一批转介与接收端回执联结，另查未匹配的记录。 |

现有材料可以写成“平台上线后的月度转介登记量较比较期增加了 30%。同期开放了历史补录，汇总记录无法区分新增转介与补录，也无法判断接收机构是否完成服务。”实际写入论文前须复核基数与时间窗。

## 资料范围

- **918 条年度致谢记录**。据《管理世界杂志》公众号的两张公开图转录，含图号和行列。名单年度为 2025 年，刊载于[《管理世界》2026 年第 2 期，第 243–244 页](https://www.ncpssd.org/journal/secure/details?params=V2ZQZUlGQnRhM3lxVEkrUDlvU2gyYk1MTU40Z0V3dGZEUlUyK2doYnREUmFEZnpkelJqMWRGbzFGd1oyQWpnSw)。3 条字形标为待复核。目录可核刊期与页码，姓名请以原刊为准。
- **14 位[健康治理与健康经济学专题同行](references/peers.md)**。每项列有公开成果与模拟自查题。单位取自论文署名或公开介绍。年度致谢只提供姓名，同名不保证同一人。
- **40 篇 2022—2026 年[同刊选读](data/papers.csv)**。38 篇据论文首页及摘要整理，另 2 篇据高校介绍整理。每条含题名、作者、方法、来源和一个对读问题。详见[索引说明](references/index-guide.md)。
- **5 篇小红书笔记、4 个账号及 2 篇署名作者笔谈**。将见刊、拟录用和退修后被拒分开，保留原帖链接。部分笔记需登录，发帖者自述没有全部独立验证。不得据此估算录用率或审稿周期。
- **案例研究与改稿**。[案例研究](references/case-study.md)比较并购、公共卫生和产业园区研究。[健康专题](references/health.md)、[写作与返修](references/workbench.md)及[投稿核查](references/journal.md)分别处理指标边界、逐条回复和投稿准备。

## 使用方法

**直接查阅**　下载离线检索页，用浏览器打开即可。勾选“精确姓名”可在致谢、专题同行、论文作者三栏之间切换。检索在本机完成，进入外部来源需联网。

**安装技能**　解压技能包，把包含 `SKILL.md` 的 `guanli-shijie` 文件夹放在 `$CODEX_HOME/skills/` 下，未设置时使用 `~/.codex/skills/`。如已有同名技能，先保留本地修改。新会话中使用 `$guanli-shijie` 调用。

**命令行查询**　在技能目录运行以下命令，使用 Python 3.9 或更新版本的标准库。

```bash
python scripts/lookup.py --name 封进
python scripts/lookup.py --topic 医保
python scripts/build_browser.py index.html
```

## 使用边界

本项目由研究者独立整理，与期刊编辑部无隶属关系。模拟追问由工具设计，不能归为任何学者的实际意见。公开包只收录研究索引、公开资料的摘要性整理、自拟示例和工具代码。未附论文全文、公众号原图、私人对话、真实审稿信、未发表稿件或个体数据。投稿前请核对[刊方须知](https://glsj.cbpt.cnki.net/EditorB2N/PromptPageInfo.aspx?c=1&t=v)和本稿通知。
