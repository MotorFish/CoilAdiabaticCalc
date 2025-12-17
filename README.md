# 线圈参数计算与绝热温升分析工具

本项目提供了一套用于计算线圈物理参数（如电阻、质量、电密）以及分析瞬态绝热温升特性的 Python 工具。

## 文件说明

*   **`coil_calculator.py`**: 主程序。
    *   **功能**: 计算环形线圈的几何参数（截面积、线长）、电气参数（电阻、功耗）以及绝热温升时间。
    *   **输入**: 槽尺寸、匝数、电流、温度限值等。
    *   **输出**: 控制台打印详细报告，保存至 `coil_calculation_result.txt`，并绘制温升曲线。

*   **`transient_thermal_analyzer.py`**: 核心算法模块（可复用）。
    *   **功能**: 封装了绝热温升的积分计算和 $T(t)$ 曲线绘制逻辑。
    *   **原理**: 基于能量平衡方程 $P \cdot dt = c \cdot m \cdot dT$，考虑电阻率随温度的变化。

*   **`adiabatic_derivation.md`**: 原理文档。
    *   **内容**: 详细记录了绝热温升时间公式及温度-时间曲线公式的数学推导过程。

## 快速开始

1.  **安装依赖**:
    需要安装 `matplotlib` 和 `numpy` 用于绘图：
    ```bash
    pip install matplotlib numpy
    ```

2.  **运行计算**:
    直接运行 `coil_calculator.py` 查看示例结果：
    ```bash
    python coil_calculator.py
    ```

## 核心算法

工具采用精确积分法计算绝热温升时间，避免了恒定电阻假设带来的误差：

$$ t = \frac{K}{\rho_{20} \cdot \alpha} \ln \left( \frac{1 + \alpha(T_{end} - 20)}{1 + \alpha(T_{start} - 20)} \right) $$

其中 $K$ 为包含材料属性、截面积和电流密度的常数因子：

$$ K = \frac{c \cdot \rho_{density} \cdot S^2}{I_{rms}^2} $$

*   $c$: 导体比热容 (J/(kg·K))
*   $\rho_{density}$: 导体密度 (kg/m³)
*   $S$: 每匝导体截面积 (m²)
*   $I_{rms}$: 电流有效值 (A)

