# Silvaco TCAD Codex Skill

面向使用本地授权 Silvaco 的器件仿真工作。支持 ATLAS 工程编写与审查、DeckBuild 复跑、网格和偏压验证、场板扫描、TonyPlot 电场核对，以及 ATLAS 双电极 SSF 日志的 I–V 提取。

## 安装到 Codex

将本仓库克隆到 Codex 的技能目录，目录名保持为 `silvaco-tcad`。默认目录是用户主目录下的 `.codex/skills`。如果已配置 `CODEX_HOME`，使用其下的 `skills`。

```powershell
$codexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$skillDir = Join-Path $codexDir 'skills'
New-Item -ItemType Directory -Path $skillDir -Force | Out-Null
git clone https://github.com/colm20060530/silvaco-tcad.git (Join-Path $skillDir 'silvaco-tcad')
```

在新对话中输入「用 `$silvaco-tcad` 审查这个 ATLAS deck，列出复跑步骤和验收口径」。也可以让 Codex 仅检查 deck，或者在已有可用环境中实际运行。

## 使用范围

- 运行需要自己的 Silvaco 安装和许可。先按安装版本核对求解器、材料模型和命令。
- 日志提取脚本使用 Python 3 标准库，处理经过验证的 ATLAS 双电极 SSF 布局。其他列布局需要单独确认。
- 仿真可信度取决于几何、物理模型、网格收敛和实验对照。原始电流未达到阈值时，脚本会保留记录并将 BV 留空。

[技能说明](SKILL.md) · [日志提取](references/extraction.md) · [上游参考与致谢](references/sources.md)

本仓库自行编写的内容采用 [MIT 许可证](LICENSE)。
