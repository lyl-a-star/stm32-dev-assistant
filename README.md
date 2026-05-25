# STM32 嵌入式开发学习助手 Agent

> 基于 AI Agent 的 STM32 开发助手，用自然语言描述需求即可自动生成 HAL 库驱动代码。

## 功能概述

用自然语言描述外设需求 → Agent 自动完成：查文档 → 生成初始化代码 → 交叉编译验证 → 硬件调试图 → 知识卡片输出

## Agent 工作流

```
用户: "配置 TIM2 产生 1kHz PWM 输出, PA0 引脚"
    │
    ▼
[需求理解] ── 解析外设类型 + 引脚映射 + 时钟配置
    │
    ▼
[代码生成] ── 查询 HAL 库文档 → 生成 C 初始化代码
    │
    ▼
[编译验证] ── arm-none-eabi-gcc 交叉编译 → 捕获错误 → 自动修复
    │
    ▼
[调试建议] ── 根据现象(LED不亮/串口无输出)给出排查步骤
    │
    ▼
[学习总结] ── 生成知识卡片: 寄存器要点 + 配置速查
```

## 支持的 STM32 外设

| 外设 | 示例指令 |
|------|---------|
| GPIO | "PA5 推挽输出, 点亮 LED" |
| TIM | "TIM2 CH1 产生 1kHz 50% 占空比 PWM" |
| USART | "USART1 115200 波特率, 中断接收" |
| ADC | "ADC1 CH0 单次转换, 读取 PA0 电压" |
| SPI | "SPI1 驱动 0.96寸 OLED (SSD1306)" |
| I2C | "I2C1 读写 EEPROM (AT24C02)" |
| DMA | "DMA1 通道1 配合 ADC 循环采集" |

## 技术栈

- **Agent 框架**: Claude Code + LangChain
- **底层模型**: Claude Sonnet 4 / DeepSeek-V3 / GPT-4o
- **编译工具链**: arm-none-eabi-gcc
- **目标芯片**: STM32F103C8T6 / STM32F407ZGT6

## 效率对比

| 指标 | 手动开发 | AI Agent | 提升 |
|------|---------|----------|------|
| 新外设配置时间 | ~40 分钟 | ~8 分钟 | **5×** |
| 代码一次编译通过率 | ~40% | ~85% | **2×** |
| 日均调用次数 | — | 80-120 次 | — |
| 单次 Token 消耗 | — | 1500-5000 | — |

## 安装运行

```bash
pip install -r requirements.txt
python stm32_agent/main.py --chip STM32F103C8T6
```

## 使用示例

```
> 请帮我生成一个定时器中断程序, TIM3 每 500ms 翻转一次 PC13 引脚电平

[Agent] 解析需求: TIM3 定时器, 500ms 周期, PC13 翻转
[Agent] 查询 HAL 库: stm32f1xx_hal_tim.h → HAL_TIM_Base_Init()
[Agent] 生成代码...
[Agent] 编译验证: arm-none-eabi-gcc -mcpu=cortex-m3 ...
[Agent] ✅ 编译通过, 0 错误, 0 警告
[Agent] 生成知识卡片: TIM3_PSC=7199, TIM3_ARR=4999, 时钟树路径: HSE→PLL→APB1
```

## License

MIT
