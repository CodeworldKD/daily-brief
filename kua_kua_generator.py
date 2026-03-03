#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🌟 夸夸生成器 - 让赞美变得简单又真诚！
一个功能强大的夸夸生成脚本，支持多种场景和个性化定制
"""

import random
from datetime import datetime

class KuaKuaGenerator:
    """夸夸生成器核心类"""
    
    def __init__(self):
        # 夸夸模板库
        self.templates = {
            'daily': [
                "你今天状态真好！看起来特别有精神！",
                "跟你聊天真开心，你总是能带来正能量！",
                "你总是那么靠谱，跟你合作特别放心！",
                "你的笑容真治愈，看到你心情就变好了！",
                "你今天穿得真好看，品味越来越棒了！"
            ],
            'work': [
                "这个方案想得太周到了，考虑得非常全面！",
                "你处理问题的方式真专业，让人佩服！",
                "有你在团队里真好，大家都觉得特别安心！",
                "你的工作效率太高了，每次都能提前完成！",
                "你这个思路一开，整个方案都活了！太厉害了！"
            ],
            'creative': [
                "你的想法总是让人眼前一亮，太有创意了！",
                "你是怎么想到这么棒的点子的？脑洞真大！",
                "这简直是天才般的想法！太让人惊艳了！",
                "你的作品总能戳中人心，太有感染力了！",
                "这审美水平，真的绝了！太会了！"
            ],
            'love': [
                "有你在身边，我什么都不怕！",
                "你总是能在我最低落的时候给我力量！",
                "认识你是我这辈子最棒的事！",
                "跟你在一起的时间总是过得特别快！",
                "你笑起来真的特别好看，我好喜欢！"
            ],
            'encourage': [
                "我就知道你能行！这种程度的困难难不倒你！",
                "你面对挑战的样子真的太帅了！",
                "就算遇到问题，你也总能找到解决办法，这就是你的超能力！",
                "不要怕，你已经做得很好了！继续加油！",
                "你一直在进步，我都看在眼里！太厉害了！"
            ]
        }
        
        # 高级夸夸组件
        self.adjectives = ["优秀", "厉害", "棒", "出色", "了不起", "优秀", "专业", "聪明", "勤奋", "善良"]
        self.actions = ["做到了", "完成了", "实现了", "创造了", "改变了", "影响了", "帮助了", "激励了"]
        self.impacts = ["让人印象深刻", "太了不起了", "真的很厉害", "让人佩服", "太棒了"]
    
    def generate_random(self, category=None):
        """生成随机夸夸"""
        if category and category in self.templates:
            return random.choice(self.templates[category])
        else:
            all_templates = [t for templates in self.templates.values() for t in templates]
            return random.choice(all_templates)
    
    def generate_advanced(self, name, thing, feeling):
        """
        高级夸夸生成器 - 使用夸夸公式
        具体事实 + 感受 + 影响
        """
        templates = [
            f"{name}，你{thing}，让我{feeling}，这样真的{random.choice(self.impacts)}！",
            f"哇！{name}你居然{thing}，太{random.choice(self.adjectives)}了，我{feeling}！",
            f"{name}，看到你{thing}，我{feeling}，你真的{random.choice(self.adjectives)}！"
        ]
        return random.choice(templates)
    
    def generate_by_occasion(self, occasion):
        """根据场合生成夸夸"""
        occasion_map = {
            'success': [
                "这都是你应得的！你付出的努力我们都看在眼里！",
                "太为你开心了！这只是开始，未来还有更多精彩等着你！",
                "你用实力证明了自己，太厉害了！"
            ],
            'birthday': [
                "生日快乐！愿你今天开开心心，未来的每一天都精彩！",
                "又长大一岁啦！你越来越优秀了，生日快乐！",
                "生日快乐！希望你的所有愿望都能实现！"
            ],
            'new_year': [
                "新年快乐！愿新的一年你能收获更多美好！",
                "新年新气象！你越来越棒了，继续加油！",
                "新年快乐！愿你在新的一年里心想事成！"
            ],
            'thank_you': [
                "谢谢你！有你真好！",
                "太感谢了！你总是这么靠谱！",
                "谢谢你的帮助，没有你我真不知道怎么办！"
            ]
        }
        return random.choice(occasion_map.get(occasion, ["你真棒！"]))
    
    def batch_generate(self, count=5, category=None):
        """批量生成夸夸"""
        return [self.generate_random(category) for _ in range(count)]
    
    def generate_love_letter_style(self, name):
        """生成情书风格的夸夸"""
        lines = [
            f"亲爱的{name}，",
            "",
            "我想告诉你，",
            f"你是我见过最{random.choice(self.adjectives)}的人，",
            f"你的存在让我的生活变得更美好，",
            "",
            f"感谢有你，{name}！",
            "",
            "你真的很棒！💝"
        ]
        return "\n".join(lines)


def print_banner():
    """打印欢迎横幅"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    🌟 夸夸生成器 🌟                            ║
║              让赞美变得简单又真诚！                             ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def interactive_mode():
    """交互模式"""
    generator = KuaKuaGenerator()
    
    print_banner()
    print("欢迎来到夸夸生成器！选择一个选项：")
    print("1. 随机生成夸夸")
    print("2. 按类别生成夸夸")
    print("3. 高级定制夸夸")
    print("4. 批量生成夸夸")
    print("5. 情书风格夸夸")
    print("0. 退出")
    
    while True:
        try:
            choice = input("\n请输入选项 (0-5): ").strip()
            
            if choice == '0':
                print("感谢使用夸夸生成器！愿你每天都被赞美包围！💕")
                break
            
            elif choice == '1':
                print(f"\n🌟 你的夸夸：{generator.generate_random()}")
            
            elif choice == '2':
                print("\n可选类别：daily(日常), work(工作), creative(创意), love(爱情), encourage(鼓励)")
                category = input("请输入类别: ").strip()
                result = generator.generate_random(category)
                print(f"\n🌟 你的夸夸：{result}")
            
            elif choice == '3':
                name = input("对方的名字: ").strip()
                thing = input("对方做了什么事 (例如：帮我整理了文件): ").strip()
                feeling = input("你的感受 (例如：特别感动): ").strip()
                result = generator.generate_advanced(name, thing, feeling)
                print(f"\n🌟 高级夸夸：{result}")
            
            elif choice == '4':
                count = int(input("要生成几条夸夸? (1-10): ").strip())
                category = input("可选类别 (直接回车跳过): ").strip() or None
                results = generator.batch_generate(min(count, 10), category)
                print(f"\n🌟 批量生成的{len(results)}条夸夸：")
                for i, kuakua in enumerate(results, 1):
                    print(f"{i}. {kuakua}")
            
            elif choice == '5':
                name = input("对方的名字: ").strip()
                result = generator.generate_love_letter_style(name)
                print(f"\n🌟 情书风格夸夸：\n{result}")
            
            else:
                print("无效选项，请重新输入！")
        
        except KeyboardInterrupt:
            print("\n\n感谢使用夸夸生成器！再见！💕")
            break
        except Exception as e:
            print(f"出错了: {e}")


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) > 1:
        # 命令行模式
        generator = KuaKuaGenerator()
        if sys.argv[1] == 'random':
            print(generator.generate_random())
        elif sys.argv[1] == 'batch' and len(sys.argv) > 2:
            count = int(sys.argv[2])
            for i, kua in enumerate(generator.batch_generate(count), 1):
                print(f"{i}. {kua}")
    else:
        # 交互模式
        interactive_mode()


if __name__ == '__main__':
    main()

