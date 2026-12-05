# 从 ATLAS 原始日志提取

`scripts/extract_atlas_iv.py` 用 Python 标准库读取实测过的 ATLAS SSF 2.0 双电极列布局，保留扫描原始次序和电流符号。格式未知、列变更、缺数据或参数无效会报错。不把其他格式猜作 SSF。原始电流列与运行时电极表应先核对一次，尤其是换求解器或换输出设置之后。

```powershell
python extract_atlas_iv.py reverse.log --electrode anode --area-cm2 0.01 --current-scale 2000 --reverse-threshold-a 0.000020 --csv reverse_iv.csv
python extract_atlas_iv.py forward.log --electrode anode --area-cm2 0.01 --current-scale 2000 --forward-target-a 4 --fit-j 300 400
```

示例中的倍率 2000 仅适用于已确认「原始 A/μm、未缩放、1000 μm 深度、半截面」的组合。4 A、20 μA 和拟合区间也仅是说明参数格式。对已是总 A 的输出取倍率 1。拟合区间由实际研究口径决定，组内用同一算法。

- 默认只输出运行数据摘要。可选 CSV 包含施加电压、器件端电压、原始电流、换算后的电流和电流密度。已有 CSV 会受到保护。
- 反向使用器件端电压的绝对值，按原始扫压顺序查首次由阈值下方到阈值的区间并线性插值。反向窗口必须是一条同方向扫描，跨偏压分支需先拆开。首点已经超过阈值时标明缺少下侧数据，未跨阈值时返回空 BV。
- 正向的 VF 使用器件端电压，按总电流首次跨越插值。Ron,sp 为指定 J 区间内所有实测采样点的最小二乘 dV/dJ。输出拟合点数和区间，点数不足则不报值。
- 脚本只对日志中的点做数值提取。工程是否完成、物理模型及扫描结束原因，要从 DeckBuild 运行记录核对。
