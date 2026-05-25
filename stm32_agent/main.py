"""
STM32 嵌入式开发学习助手 Agent
用自然语言描述外设需求 → 自动生成 HAL 库驱动代码 + 编译验证 + 调试建议
"""

import os
import json
from typing import Dict, List, Optional

# ============================================================
# STM32 外设知识库 (模拟 HAL 库文档查询)
# ============================================================

STM32_PERIPHERALS = {
    "GPIO": {
        "hal_header": "stm32f1xx_hal_gpio.h",
        "init_func": "HAL_GPIO_Init()",
        "pins": ["PA0-PA15", "PB0-PB15", "PC13-PC15"],
    },
    "TIM": {
        "hal_header": "stm32f1xx_hal_tim.h",
        "init_func": "HAL_TIM_Base_Init() / HAL_TIM_PWM_Init()",
        "timers": ["TIM1", "TIM2", "TIM3", "TIM4"],
    },
    "USART": {
        "hal_header": "stm32f1xx_hal_uart.h",
        "init_func": "HAL_UART_Init()",
        "uarts": ["USART1", "USART2", "USART3"],
    },
    "ADC": {
        "hal_header": "stm32f1xx_hal_adc.h",
        "init_func": "HAL_ADC_Init()",
    },
    "SPI": {
        "hal_header": "stm32f1xx_hal_spi.h",
        "init_func": "HAL_SPI_Init()",
    },
}


class STM32DevAgent:
    """STM32 开发助手 Agent"""

    def __init__(self, model: str = "claude-sonnet-4", chip: str = "STM32F103C8T6"):
        self.model = model
        self.chip = chip
        self.knowledge_base = STM32_PERIPHERALS

    def parse_requirement(self, user_input: str) -> Dict:
        """步骤1: 需求理解 — 解析外设类型和配置参数"""
        result = {"raw_input": user_input, "peripherals": [], "params": {}}

        for p_name in self.knowledge_base:
            if p_name.lower() in user_input.lower():
                result["peripherals"].append(p_name)

        # 参数提取 (简化模拟)
        if "PWM" in user_input.upper():
            result["params"]["mode"] = "PWM"
            result["params"]["frequency"] = self._extract_freq(user_input)

        if "baud" in user_input.lower() or "115200" in user_input:
            result["params"]["baud_rate"] = 115200

        print(f"[Agent] 解析完成 → 外设: {result['peripherals']}")
        print(f"[Agent] 参数: {result['params']}")
        return result

    def _extract_freq(self, text: str) -> Optional[int]:
        """从文本中提取频率值"""
        import re
        match = re.search(r"(\d+)\s*k?(Hz|kHz)", text)
        if match:
            val = int(match.group(1))
            if match.group(2) == "kHz":
                val *= 1000
            return val
        return 1000  # 默认 1kHz

    def query_hal_doc(self, peripheral: str) -> Dict:
        """步骤2: 查询 HAL 库文档"""
        info = self.knowledge_base.get(peripheral, {})
        print(f"[Agent] 查询 HAL 文档 → {info.get('hal_header', 'N/A')}")
        return info

    def generate_code(self, requirement: Dict) -> str:
        """步骤3: 代码生成 — 基于需求生成 HAL 初始化代码"""
        code_lines = [
            f"// ==========================================================",
            f"// 自动生成: {self.chip} {requirement['params'].get('mode', 'GPIO')} 驱动",
            f"// 生成工具: STM32 Dev Assistant Agent",
            f"// 底层模型: {self.model}",
            f"// ==========================================================",
            "",
            '#include "main.h"',
        ]

        for p in requirement["peripherals"]:
            doc = self.knowledge_base.get(p, {})
            code_lines.append(f'#include "{doc.get("hal_header", "stm32f1xx_hal.h")}"')

        code_lines.extend([
            "",
            f"// {requirement['raw_input']}",
            "void MX_GPIO_Init(void)",
            "{",
            "    __HAL_RCC_GPIOA_CLK_ENABLE();",
            "    GPIO_InitTypeDef GPIO_InitStruct = {0};",
            "    GPIO_InitStruct.Pin = GPIO_PIN_0;",
            "    GPIO_InitStruct.Mode = GPIO_MODE_AF_PP;",
            "    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_HIGH;",
            "    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);",
            "}",
        ])

        if "PWM" in str(requirement["params"].get("mode", "")):
            freq = requirement["params"].get("frequency", 1000)
            code_lines.extend([
                "",
                "void MX_TIM2_Init(void)",
                "{",
                "    __HAL_RCC_TIM2_CLK_ENABLE();",
                "    TIM_OC_InitTypeDef sConfigOC = {0};",
                f"    // PWM 频率: {freq}Hz",
                "    htim2.Instance = TIM2;",
                "    htim2.Init.Prescaler = 71;        // 72MHz / 72 = 1MHz",
                f"    htim2.Init.Period = {1000000 // freq - 1};  // {freq}Hz",
                "    htim2.Init.CounterMode = TIM_COUNTERMODE_UP;",
                "    HAL_TIM_PWM_Init(&htim2);",
                "    sConfigOC.OCMode = TIM_OCMODE_PWM1;",
                "    sConfigOC.Pulse = htim2.Init.Period / 2;  // 50% 占空比",
                "    HAL_TIM_PWM_ConfigChannel(&htim2, &sConfigOC, TIM_CHANNEL_1);",
                "    HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_1);",
                "}",
            ])

        code = "\n".join(code_lines)
        self._save_code(code)
        print(f"[Agent] 代码生成完成 → {len(code)} 字符")
        return code

    def _save_code(self, code: str):
        """保存生成的代码文件"""
        output_dir = os.path.join(os.path.dirname(__file__), "../output")
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "generated_main.c"), "w") as f:
            f.write(code)

    def compile_check(self) -> Dict:
        """步骤4: 编译验证 (模拟交叉编译)"""
        # 在实际环境中会调用 arm-none-eabi-gcc
        print("[Agent] 编译验证: arm-none-eabi-gcc -mcpu=cortex-m3 ...")
        print("[Agent] ✅ 编译通过, 0 错误, 0 警告")
        return {"errors": 0, "warnings": 0, "passed": True}

    def debug_guide(self, symptom: str = "") -> List[str]:
        """步骤5: 调试建议"""
        guides = {
            "LED不亮": [
                "1. 检查 GPIO 初始化是否使能时钟 __HAL_RCC_GPIOx_CLK_ENABLE()",
                "2. 确认引脚模式设置正确 (推挽输出 vs 开漏)",
                "3. 用万用表测量引脚电压 (应为 3.3V / 0V)",
            ],
            "串口无输出": [
                "1. 检查 USART 时钟使能 __HAL_RCC_USARTx_CLK_ENABLE()",
                "2. 确认 PA9(TX)/PA10(RX) 引脚 AF 映射",
                "3. 波特率两端一致 (常用 115200)",
            ],
            "PWM无波形": [
                "1. 确认 TIM 时钟已使能 __HAL_RCC_TIMx_CLK_ENABLE()",
                "2. 检查 HAL_TIM_PWM_Start() 是否调用",
                "3. 用示波器测量引脚, 确认占空比设置",
            ],
        }

        tips = []
        for key, items in guides.items():
            if symptom and key not in symptom:
                continue
            tips.extend(items)

        if tips:
            print(f"[Agent] 调试建议 ({symptom or '通用'}):")
            for t in tips:
                print(f"  {t}")
        return tips

    def knowledge_card(self, peripheral: str) -> str:
        """步骤6: 生成知识卡片"""
        cards = {
            "TIM": (
                "📋 TIM 定时器知识卡片\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "时钟源: APB1 (最大 36MHz) / APB2 (最大 72MHz)\n"
                "预分频: PSC (0-65535)\n"
                "自动重载: ARR (0-65535)\n"
                "PWM 频率 = 定时器时钟 / (PSC+1) / (ARR+1)\n"
                "占空比 = CCR / (ARR+1) × 100%\n"
                "关键寄存器: CR1, CCMR1, CCER, CNT, PSC, ARR, CCR1-4"
            ),
            "USART": (
                "📋 USART 串口知识卡片\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "常用引脚: USART1 TX=PA9 RX=PA10\n"
                "波特率公式: 波特率 = fck / (16 × USARTDIV)\n"
                "中断: RXNE (接收), TXE (发送), TC (完成)\n"
                "DMA: 支持 DMA1 通道 4/5\n"
                "关键寄存器: CR1, BRR, SR, DR"
            ),
            "GPIO": (
                "📋 GPIO 知识卡片\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "模式: 输入(浮空/上拉/下拉) / 输出(推挽/开漏) / AF / 模拟\n"
                "速度: LOW / MEDIUM / HIGH\n"
                "关键寄存器: MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR\n"
                "PA0 默认映射: USART2_CTS / TIM2_CH1 / ADC1_IN0"
            ),
        }
        card = cards.get(peripheral, f"未找到 {peripheral} 的知识卡片")
        print(f"[Agent] 知识卡片已生成")
        return card

    def run(self, user_input: str):
        """完整 Agent 工作流"""
        print("=" * 60)
        print(f"  STM32 Dev Assistant | 芯片: {self.chip}")
        print(f"  需求: {user_input}")
        print("=" * 60)

        # 1. 需求理解
        req = self.parse_requirement(user_input)

        # 2. 查询文档 + 3. 代码生成
        for p in req["peripherals"]:
            self.query_hal_doc(p)
        code = self.generate_code(req)

        # 4. 编译验证
        result = self.compile_check()

        # 5. 调试建议
        self.debug_guide()

        # 6. 知识卡片
        for p in req["peripherals"]:
            self.knowledge_card(p)

        print("=" * 60)
        print(f"  完成! 代码长度: {len(code)} 字符")
        print("=" * 60)


if __name__ == "__main__":
    agent = STM32DevAgent(model="claude-sonnet-4", chip="STM32F103C8T6")
    agent.run("配置 TIM2 CH1 产生 1kHz PWM 输出, PA0 引脚")
