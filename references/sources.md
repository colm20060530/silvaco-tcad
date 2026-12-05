# 工作流来源

以下仓库用于比较工程做法。此技能的说明与提取脚本独立编写。

- [eastsheng / silvaco_tcad_skill](https://github.com/eastsheng/silvaco_tcad_skill/blob/main/SKILL.md) — ATLAS 优先的建模顺序、模型参数依据、扫压初态与 TonyPlot 定量检查，落实在 [ATLAS 工作流](atlas-workflow.md)。方法独立归纳，原仓库的说明与脚本由上游链接访问。
- [Mor223 / Silvaco-simulation-by-agent](https://github.com/Mor223/Silvaco-simulation-by-agent/blob/main/skills/nl_to_silvaco_simulation/SKILL.md) — 需求输入确认、结构与电学求解分离、静态检查、首个错误定位，落实在 [输入与静态检查](deck-preflight.md)。上游仓库采用 [MIT 许可证](https://github.com/Mor223/Silvaco-simulation-by-agent/blob/main/LICENSE)。
- [Greatlovers / codex-sentaurus-skill](https://github.com/Greatlovers/codex-sentaurus-skill/blob/main/SKILL.md) — 保持源工程、识别依赖、以输出和日志验收。
- [HanKin666 / sentaurus-mcp](https://github.com/HanKin666/sentaurus-mcp/blob/main/README.en.md) — 每个实验保存输入与参数、记录运行阶段及输出。
- [Sentaurus Workbench 二极管示例](https://github.com/ananthakrishnan754/sentaurus-tcad-pn-diode/blob/main/SWB_SETUP_GUIDE.md) — 结构、网格、求解和可视化分阶段，先验一个分支再扩全组。
- [Silvaco 官方 SiC 反向 I–V 示例](https://silvaco.com/examples/examples-tcad/examples-tcad-technology/examples-tcad-technology-power-and-rf/examples-tcad-technology-power-and-rf-sic/sic-power-ex06/) — 核对反向扫压与碰撞电离模型的实现模式。与项目剖面及材料参数仍须逐项对应。
