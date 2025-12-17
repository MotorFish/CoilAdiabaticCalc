"""
环形线圈参数计算脚本
计算导体截面积、电密、实际线径、电阻、绝热温升时间等参数
"""

import math

class CoilCalculator:
    """环形线圈计算器"""
    
    # 物理常数
    COPPER_DENSITY = 8960  # 铜的密度 kg/m³
    COPPER_SPECIFIC_HEAT = 385  # 铜的比热容 J/(kg·K)
    
    # 铜电阻率温度系数表 (Ω·m)
    # 参考值：20℃时电阻率为 1.724e-8 Ω·m
    @staticmethod
    def get_resistivity(temperature):
        """
        根据温度获取铜的电阻率
        使用线性近似: ρ(T) = ρ₀[1 + α(T - T₀)]
        其中: ρ₀ = 1.724e-8 Ω·m (20℃)
              α = 0.00393 /℃ (温度系数)
        """
        rho_20 = 1.724e-8  # 20℃时的电阻率
        alpha = 0.00393    # 温度系数
        T0 = 20            # 参考温度
        
        return rho_20 * (1 + alpha * (temperature - T0))
    
    def __init__(self, slot_width, slot_height, fill_factor, num_conductors_per_slot, 
                 current, temp_limit, initial_temp=20, inner_diameter=None, 
                 outer_diameter=None, mean_turn_length=None):
        """
        初始化线圈计算器
        
        参数:
            slot_width: 槽宽 (mm)
            slot_height: 槽高 (mm)
            fill_factor: 铜满率 (0-1之间)
            num_conductors_per_slot: 每槽导体数
            current: 电流幅值 (A)
            temp_limit: 温度限值 (℃)
            initial_temp: 初始温度 (℃), 默认20℃
            inner_diameter: 定子内径 (mm), 可选
            outer_diameter: 定子外径 (mm), 可选
            mean_turn_length: 平均匝长 (mm), 如果不提供则根据内外径计算
        """
        self.slot_width = slot_width  # mm
        self.slot_height = slot_height  # mm
        self.fill_factor = fill_factor
        self.num_conductors_per_slot = num_conductors_per_slot
        self.current = current  # A (电流幅值)
        self.temp_limit = temp_limit  # ℃
        self.initial_temp = initial_temp  # ℃
        self.inner_diameter = inner_diameter  # mm
        self.outer_diameter = outer_diameter  # mm
        
        # 计算平均匝长
        if mean_turn_length is not None:
            # 使用用户提供的平均匝长
            self.mean_turn_length = mean_turn_length
        elif inner_diameter is not None and outer_diameter is not None:
            # 根据内外径计算平均匝长
            # 平均直径 = (内径 + 外径) / 2
            # 平均匝长 = π × 平均直径
            mean_diameter = (inner_diameter + outer_diameter) / 2
            self.mean_turn_length = math.pi * mean_diameter
        
        # 执行计算
        self.calculate()
    
    def calculate(self):
        """执行所有计算"""
        # 1. 计算槽面积 (mm^2)
        self.slot_area = self.slot_width * self.slot_height
        
        # 2. 计算单根导体截面积 (mm^2)
        self.conductor_area = (self.slot_area * self.fill_factor) / self.num_conductors_per_slot
        
        # 3. 计算电流密度 (Arms/mm^2)
        self.current_density = (self.current / math.sqrt(2)) / self.conductor_area
        
        # 4. 计算实际线径 (mm) - 假设为圆形导线
        self.wire_diameter = math.sqrt(4 * self.conductor_area / math.pi)
        
        # 5. 计算总线长 (mm)
        self.total_length = self.mean_turn_length * self.num_conductors_per_slot
        
        # 6. 计算电阻 - 使用温度限值对应的电阻率
        resistivity_limit = self.get_resistivity(self.temp_limit)  # Ω·m
        self.resistance = (resistivity_limit * self.total_length * 1e-3) / (self.conductor_area * 1e-6)  # Ω
        
        # 7. 计算初始温度下的电阻
        resistivity_initial = self.get_resistivity(self.initial_temp)  # Ω·m
        self.resistance_initial = (resistivity_initial * self.total_length * 1e-3) / (self.conductor_area * 1e-6)  # Ω
        
        # 8. 计算功耗 (W) - 使用电流幅值对应的有效值平方
        # P = I_rms^2 * R = (I_peak^2 / 2) * R
        self.power_loss = (self.current ** 2 / 2) * self.resistance_initial
        
        # 9. 计算绝热温升时间 (使用提取的工具类)
        from transient_thermal_analyzer import TransientThermalAnalyzer
        
        analyzer = TransientThermalAnalyzer(
            conductor_area_mm2=self.conductor_area,
            current=self.current,
            is_peak_current=True # 输入的是电流幅值
        )
        
        self.adiabatic_time = analyzer.calculate_time_duration(self.initial_temp, self.temp_limit)
        
        # 保存 analyzer 实例供绘图使用
        self.thermal_analyzer = analyzer
    
    def print_results(self):
        """打印计算结果并保存到文件"""
        
        # 准备输出内容
        lines = []
        lines.append("=" * 60)
        lines.append("环形线圈参数计算结果")
        lines.append("=" * 60)
        
        lines.append("\n【输入参数】")
        lines.append(f"  槽宽:           {self.slot_width:.2f} mm")
        lines.append(f"  槽高:           {self.slot_height:.2f} mm")
        lines.append(f"  槽面积:         {self.slot_area:.2f} mm^2")
        if self.inner_diameter is not None and self.outer_diameter is not None:
            lines.append(f"  定子内径:       {self.inner_diameter:.2f} mm")
            lines.append(f"  定子外径:       {self.outer_diameter:.2f} mm")
            mean_dia = (self.inner_diameter + self.outer_diameter) / 2
            lines.append(f"  平均直径:       {mean_dia:.2f} mm")
        lines.append(f"  铜满率:         {self.fill_factor * 100:.1f} %")
        lines.append(f"  匝数:           {self.num_conductors_per_slot/2}")
        lines.append(f"  每槽导体数:     {self.num_conductors_per_slot}")
        lines.append(f"  电流幅值:       {self.current:.2f} A")
        lines.append(f"  初始温度:       {self.initial_temp:.1f} C")
        lines.append(f"  温度限值:       {self.temp_limit:.1f} C")
        lines.append(f"  温升:           {self.temp_limit - self.initial_temp:.1f} K")
        lines.append(f"  平均匝长:       {self.mean_turn_length:.2f} mm")
        
        lines.append("\n【计算结果】")
        lines.append(f"  单根导体截面积: {self.conductor_area:.4f} mm^2")
        lines.append(f"  电流密度:       {self.current_density:.2f} A/mm^2")
        lines.append(f"  实际线径:       {self.wire_diameter:.4f} mm")
        lines.append(f"  总线长:         {self.total_length:.2f} mm = {self.total_length/1000:.3f} m")
        
        lines.append(f"\n【电阻计算】")
        lines.append(f"  初始温度({self.initial_temp}C)电阻率: {self.get_resistivity(self.initial_temp):.6e} Ohm·m")
        lines.append(f"  初始温度电阻:   {self.resistance_initial:.6f} Ohm")
        lines.append(f"  温度限值({self.temp_limit}C)电阻率: {self.get_resistivity(self.temp_limit):.6e} Ohm·m")
        lines.append(f"  温度限值电阻:   {self.resistance:.6f} Ohm")
        lines.append(f"  初始功耗:       {self.power_loss:.2f} W")
        
        lines.append(f"\n【绝热温升时间】")
        lines.append(f"  绝热时间:       {self.adiabatic_time:.4f} 秒")
        lines.append(f"                  {self.adiabatic_time * 1000:.2f} 毫秒")
        if self.adiabatic_time >= 60:
            lines.append(f"                  {self.adiabatic_time / 60:.2f} 分钟")
        
        lines.append("=" * 60)
        
        # 打印到控制台
        output_text = "\n".join(lines)
        print(output_text)
        
        # 保存到文件
        try:
            with open("coil_calculation_result.txt", "w", encoding="utf-8") as f:
                f.write(output_text)
            print("\n结果已保存至: coil_calculation_result.txt")
        except Exception as e:
            print(f"\n保存文件失败: {e}")

    def plot_adiabatic_rise(self):
        """
        绘制绝热温升过程中的温度曲线和电阻率变化曲线
        """
        if hasattr(self, 'thermal_analyzer'):
            self.thermal_analyzer.plot_analysis(
                start_temp=self.initial_temp,
                end_temp=self.temp_limit,
                title=f'绝热温升过程 (电流幅值={self.current}A, 温升={self.temp_limit - self.initial_temp:.1f}K)'
            )
        else:
            print("错误: 未找到热分析器实例，请先运行 calculate()")

def main():
    """主函数 - 示例计算"""
    print("环形线圈参数计算器\n")
    
    # 示例1: 使用内外径计算
    print("\n示例1: 定子环形线圈（使用内外径）")
    calculator1 = CoilCalculator(
        slot_width=5.13,          # 槽宽 10mm
        slot_height=5.05,         # 槽高 15mm
        fill_factor=0.5,        # 铜满率 50%
        num_conductors_per_slot=370*2,              # 370匝
        current=1,             # 1A峰值电流
        temp_limit=120,         # 温度限值 120℃
        initial_temp=40,        # 初始温度 40℃
        inner_diameter=12.9,      # 定子槽内径 10.7mm
        outer_diameter=25-2*1.2       # 定子外径 25mm-2*1.2mm=22.6mm
    )
    calculator1.print_results()
    
    # 绘制曲线
    calculator1.plot_adiabatic_rise()

if __name__ == "__main__":
    main()
