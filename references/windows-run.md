# Windows 上复跑

从快捷方式或安装目录查到 DeckBuild、ATLAS 与 TonyPlot，确认实际版本和许可。设一个独立、可写的运行目录，把主 deck 及相对路径依赖放齐。保持原始工程、独立算例及其输出可追溯。

- 图形方式：打开 DeckBuild，加载主 deck，核对当前工作目录，启动 Run。结束后用 TonyPlot 打开对应偏压快照，检查坐标方向、电极边界和场峰。
- 命令行方式：以已安装版本的帮助和手册为准。某些 Windows 版本的启动器会把批处理转给单独的 `dbascii.exe`。以下形式在 DeckBuild 5.0.10.R、ATLAS 5.30.0.R 的 Windows 环境用过。将变量换成实际绝对路径，并先确认输出名没有冲突。

```powershell
Set-Location -LiteralPath $runDirectory
$env:SILVACO = $silvacoRoot
$env:PATH = (Join-Path $silvacoRoot 'exe') + ';' + $env:PATH
& $dbasciiPath -run 'case.in' -outfile 'case_runtime.out'
```

用运行日志确认实际 ATLAS 版本、目标 SOLVE 步和保存动作。检查原始电极 I–V 日志及对应结构。低压诊断与正式耐压扫描分别记录。遇到大网格内存错误时，先用粗网格定位失败阶段，再为正式结果做网格复核。
