# 绝热温升计算原理与推导

本文档详细说明了 `coil_calculator.py` 中绝热温升时间计算及温升曲线 $T(t)$ 的数学推导过程。

## 1. 物理模型

绝热温升假设在极短时间内，导体产生的焦耳热全部用于提升自身温度，不向环境散热。

**能量平衡方程：**
$$ P \cdot dt = c \cdot m \cdot dT $$

其中：
*   $P = I_{rms}^2 \cdot R(T)$ ：加热功率 (W)，随温度变化的电阻导致功率变化
*   $c$ ：材料比热容 (J/(kg·K))，铜取 385
*   $m$ ：导体质量 (kg)
*   $dt$ ：时间微分 (s)
*   $dT$ ：温度微分 (K)

## 2. 变量代换与展开

将电阻和质量公式展开：
$$ R(T) = \rho(T) \frac{L}{S} $$
$$ m = \rho_{density} \cdot S \cdot L $$

*   $\rho(T)$：随温度变化的电阻率 ($\Omega \cdot m$)
*   $L$：导体总长度 (m)
*   $S$：导体截面积 ($m^2$)
*   $\rho_{density}$：材料密度 ($kg/m^3$)，铜取 8960

代入能量方程并约去 $L$：
$$ I_{rms}^2 \cdot \left( \rho(T) \frac{L}{S} \right) \cdot dt = c \cdot (\rho_{density} \cdot S \cdot L) \cdot dT $$

## 3. 微分方程推导

整理得到**时间微分表达式**：
$$ dt = \left( \frac{c \cdot \rho_{density} \cdot S^2}{I_{rms}^2} \right) \cdot \frac{1}{\rho(T)} \cdot dT $$

引入电阻率温度系数（线性近似）：
$$ \rho(T) = \rho_{20} [1 + \alpha (T - 20)] $$

*   $\rho_{20} = 1.724 \times 10^{-8} \, \Omega \cdot m$ (20℃时电阻率)
*   $\alpha = 0.00393 \, /^\circ C$ (温度系数)

令常数因子 $K$（对应代码中的 `factor`）：
$$ K = \frac{c \cdot \rho_{density} \cdot S^2}{I_{rms}^2} $$

则微分方程简化为：
$$ dt = \frac{K}{\rho_{20} [1 + \alpha (T - 20)]} \cdot dT $$

## 4. 绝热时间计算 (积分推导)

对上述方程从初始温度 $T_{start}$ 到 终点温度 $T_{end}$ 进行积分：

$$ t = \int_{0}^{t} dt = \frac{K}{\rho_{20}} \int_{T_{start}}^{T_{end}} \frac{1}{1 + \alpha (T - 20)} dT $$

使用换元法，令 $u = 1 + \alpha(T - 20)$，则 $du = \alpha dT \Rightarrow dT = \frac{1}{\alpha} du$。

$$ t = \frac{K}{\rho_{20} \cdot \alpha} \int_{u_{start}}^{u_{end}} \frac{1}{u} du $$
$$ t = \frac{K}{\rho_{20} \cdot \alpha} \left[ \ln(u) \right]_{u_{start}}^{u_{end}} $$

**最终时间公式：**
$$ t = \frac{K}{\rho_{20} \cdot \alpha} \ln \left( \frac{1 + \alpha(T_{end} - 20)}{1 + \alpha(T_{start} - 20)} \right) $$

## 5. 温升曲线 $T(t)$ 推导 (逆运算)

为了绘制曲线，我们需要求出温度 $T$ 关于时间 $t$ 的函数。由积分结果出发：

$$ t = \frac{K}{\rho_{20} \cdot \alpha} \ln \left( \frac{1 + \alpha(T(t) - 20)}{1 + \alpha(T_{start} - 20)} \right) $$

令系数 $C_1$（对应代码中的 `c1`）：
$$ C_1 = \frac{\rho_{20} \cdot \alpha}{K} $$

方程变为：
$$ C_1 \cdot t = \ln \left( \frac{1 + \alpha(T(t) - 20)}{1 + \alpha(T_{start} - 20)} \right) $$

两边取指数 $e$：
$$ e^{C_1 t} = \frac{1 + \alpha(T(t) - 20)}{1 + \alpha(T_{start} - 20)} $$

令初始项 $Term_{start} = 1 + \alpha(T_{start} - 20)$，移项解 $T(t)$：
$$ Term_{start} \cdot e^{C_1 t} = 1 + \alpha(T(t) - 20) $$
$$ Term_{start} \cdot e^{C_1 t} - 1 = \alpha(T(t) - 20) $$

**最终温升曲线公式：**
$$ T(t) = 20 + \frac{Term_{start} \cdot e^{C_1 t} - 1}{\alpha} $$

这个公式表明，在绝热条件下（恒流源驱动），由于电阻随温度升高而增大，功率也会随之增大，导致温度呈**指数级**上升。

## 6. 代码对应关系

| 数学符号 | 代码变量 (`coil_calculator.py`) | 说明 |
| :--- | :--- | :--- |
| $K$ | `factor` | 包含比热容、密度、截面积、电流的常数项 |
| $\rho_{20}$ | `rho_20` | 20℃时的铜电阻率 |
| $\alpha$ | `alpha` | 电阻率温度系数 |
| $Term_{start}$ | `term_start` | 积分项中的分母部分 |
| $Term_{end}$ | `term_end` | 积分项中的分子部分 |
| $\frac{1}{\rho_{20} \alpha} \ln(\dots)$ | `integral_val` | 积分计算结果 |
| $t$ | `self.adiabatic_time` | 最终计算出的绝热时间 |
| $C_1$ | `c1` | 绘图方法中用于逆推 $T(t)$ 的系数 |

