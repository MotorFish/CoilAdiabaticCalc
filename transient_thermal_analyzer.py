"""
线圈瞬态温升分析工具
用于计算绝热条件下的温升时间、温度变化曲线等。
"""

import math
import numpy as np
import matplotlib.pyplot as plt

# 默认材料属性 (铜)
COPPER_PROPS = {
    'name': 'Copper',
    'density': 8960,          # kg/m³
    'specific_heat': 385,     # J/(kg·K)
    'rho_20': 1.724e-8,       # Ω·m at 20℃
    'alpha': 0.00393          # /℃
}

class TransientThermalAnalyzer:
    """
    线圈瞬态温升分析器 (绝热模型)
    
    基于能量平衡方程: P*dt = c*m*dT
    推导出: t = K * ∫(1/ρ(T)) dT
    """
    
    def __init__(self, conductor_area_mm2, current, is_peak_current=True, material_props=None):
        """
        初始化分析器
        
        Args:
            conductor_area_mm2 (float): 导体截面积 (mm²)
            current (float): 电流大小 (A)
            is_peak_current (bool): 输入电流是否为峰值 (True=峰值, False=有效值)
            material_props (dict, optional): 材料属性字典，默认使用铜
        """
        self.area_m2 = conductor_area_mm2 * 1e-6
        self.material = material_props if material_props else COPPER_PROPS
        
        # 计算有效值平方
        if is_peak_current:
            self.i_rms_sq = (current ** 2) / 2
        else:
            self.i_rms_sq = current ** 2
            
        self.current_display = current
        self.is_peak = is_peak_current
        
        # 计算热时间常数因子 K
        # K = (c * density * S^2) / I_rms^2
        # dt = (K / rho(T)) * dT
        self.factor = (self.material['specific_heat'] * 
                      self.material['density'] * 
                      self.area_m2 ** 2) / self.i_rms_sq
                      
        # 计算指数系数 C1 = (rho_20 * alpha) / K
        # 用于 T(t) = 20 + [ (1 + alpha*(T_start-20)) * exp(C1 * t) - 1 ] / alpha
        self.c1 = (self.material['rho_20'] * self.material['alpha']) / self.factor

    def calculate_time_duration(self, start_temp, end_temp):
        """
        计算从起始温度上升到终止温度所需的时间 (秒)
        
        Args:
            start_temp (float): 起始温度 (℃)
            end_temp (float): 终止温度 (℃)
            
        Returns:
            float: 绝热温升时间 (秒)
        """
        rho_20 = self.material['rho_20']
        alpha = self.material['alpha']
        
        term_end = 1 + alpha * (end_temp - 20)
        term_start = 1 + alpha * (start_temp - 20)
        
        # 积分结果: t = (K / (rho_20 * alpha)) * ln(term_end / term_start)
        integral_part = (1 / (rho_20 * alpha)) * math.log(term_end / term_start)
        
        return self.factor * integral_part

    def calculate_temp_at_time(self, start_temp, time_seconds):
        """
        计算经过特定时间后的温度
        
        Args:
            start_temp (float): 起始温度 (℃)
            time_seconds (float): 持续时间 (秒)
            
        Returns:
            float: 最终温度 (℃)
        """
        alpha = self.material['alpha']
        term_start = 1 + alpha * (start_temp - 20)
        
        # 公式: T(t) = 20 + [ term_start * exp(C1 * t) - 1 ] / alpha
        temp = 20 + (term_start * math.exp(self.c1 * time_seconds) - 1) / alpha
        return temp

    def plot_analysis(self, start_temp, end_temp, title=None):
        """
        绘制温升分析曲线
        
        Args:
            start_temp (float): 起始温度 (℃)
            end_temp (float): 终止/目标温度 (℃)
            title (str, optional): 图表标题
        """
        # 计算总时间
        duration = self.calculate_time_duration(start_temp, end_temp)
        
        # 生成时间序列
        t = np.linspace(0, duration, 200)
        
        # 计算对应的温度序列 (复用 C1 系数)
        # T(t) = 20 + [ (1 + alpha*(T_start-20)) * exp(C1 * t) - 1 ] / alpha
        alpha = self.material['alpha']
        term_start = 1 + alpha * (start_temp - 20)
        temp_t = 20 + (term_start * np.exp(self.c1 * t) - 1) / alpha
        
        # 计算对应的电阻率序列
        rho_t = self.material['rho_20'] * (1 + alpha * (temp_t - 20))
        
        # 设置绘图风格
        plt.style.use('bmh') # 使用一种比较美观的内置样式
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'Arial']
        plt.rcParams['axes.unicode_minus'] = False
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
        
        if title:
            fig.suptitle(title, fontsize=16)
        else:
            current_str = f"{self.current_display}A {'Peak' if self.is_peak else 'RMS'}"
            fig.suptitle(f'线圈绝热温升特性 ({current_str}, {self.area_m2*1e6:.4f}mm^2)', fontsize=16)

        # 1. 温升曲线
        ax1.plot(t, temp_t, 'r-', linewidth=2, label='Temperature')
        ax1.set_ylabel('温度 Temperature (°C)', fontsize=12)
        ax1.grid(True, linestyle='--', alpha=0.7)
        ax1.axhline(y=end_temp, color='k', linestyle=':', label=f'Limit {end_temp}°C')
        
        # 标注
        ax1.plot(t[-1], temp_t[-1], 'ro')
        ax1.annotate(f'{temp_t[-1]:.1f}°C\n{t[-1]:.3f}s', 
                     xy=(t[-1], temp_t[-1]), xytext=(-40, 20),
                     textcoords='offset points', arrowprops=dict(arrowstyle='->'))
        ax1.legend(loc='upper left')
        
        # 2. 电阻率曲线
        ax2.plot(t, rho_t * 1e8, 'b-', linewidth=2, label='Resistivity')
        ax2.set_ylabel(r'电阻率 Resistivity ($10^{-8} \Omega \cdot m$)', fontsize=12)
        ax2.set_xlabel('时间 Time (s)', fontsize=12)
        ax2.grid(True, linestyle='--', alpha=0.7)
        
        # 标注
        ax2.plot(t[-1], rho_t[-1] * 1e8, 'bo')
        ax2.annotate(f'{rho_t[-1]*1e8:.3f}\n{t[-1]:.3f}s', 
                     xy=(t[-1], rho_t[-1]*1e8), xytext=(-40, 20),
                     textcoords='offset points', arrowprops=dict(arrowstyle='->'))
        ax2.legend(loc='upper left')
        
        plt.tight_layout()
        plt.show()

# --- 简单测试代码 ---
if __name__ == "__main__":
    print("Testing TransientThermalAnalyzer...")
    
    # 示例参数
    analyzer = TransientThermalAnalyzer(
        conductor_area_mm2=0.035, # 假设值
        current=1.0, 
        is_peak_current=True
    )
    
    t_start = 40
    t_end = 120
    
    time_needed = analyzer.calculate_time_duration(t_start, t_end)
    print(f"Time to rise from {t_start}°C to {t_end}°C: {time_needed:.4f} s")
    
    temp_check = analyzer.calculate_temp_at_time(t_start, time_needed)
    print(f"Temperature at {time_needed:.4f} s: {temp_check:.4f} °C")
    
    # 只要运行此文件，就会弹出演示图表
    analyzer.plot_analysis(t_start, t_end)

