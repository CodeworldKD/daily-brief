#!/usr/bin/env python3
"""
简单的计算器 app
MVP：实现加减乘除
"""

import tkinter as tk
from tkinter import ttk

class CalculatorApp:
    """计算器应用"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("计算器")
        self.root.geometry("300x400")
        
        # 显示区域
        self.display_var = tk.StringVar()
        self.display_var.set("0")
        
        # 创建界面
        self.create_widgets()
        
        # 计算状态
        self.current_number = ""
        self.previous_number = ""
        self.operation = ""
        self.should_reset_display = False
    
    def create_widgets(self):
        """创建界面组件"""
        
        # 显示框
        display_frame = ttk.Frame(self.root, padding="10")
        display_frame.pack(fill=tk.X)
        
        display = ttk.Entry(
            display_frame, 
            textvariable=self.display_var,
            font=('Arial', 24),
            justify=tk.RIGHT
        )
        display.pack(fill=tk.X, ipady=10)
        
        # 按钮区域
        buttons_frame = ttk.Frame(self.root, padding="10")
        buttons_frame.pack(fill=tk.BOTH, expand=True)
        
        # 按钮布局
        buttons = [
            '7', '8', '9', '/',
            '4', '5', '6', '*',
            '1', '2', '3', '-',
            '0', '.', '=', '+'
        ]
        
        # 创建按钮
        row = 0
        col = 0
        for button in buttons:
            cmd = lambda x=button: self.on_button_click(x)
            ttk.Button(
                buttons_frame,
                text=button,
                command=cmd
            ).grid(row=row, column=col, sticky=tk.NSEW, padx=2, pady=2)
            
            col += 1
            if col > 3:
                col = 0
                row += 1
        
        # 清除按钮
        ttk.Button(
            buttons_frame,
            text="C",
            command=self.clear
        ).grid(row=row, column=0, columnspan=2, sticky=tk.NSEW, padx=2, pady=2)
        
        # 配置网格权重
        for i in range(4):
            buttons_frame.grid_columnconfigure(i, weight=1)
        for i in range(5):
            buttons_frame.grid_rowconfigure(i, weight=1)
    
    def on_button_click(self, button):
        """按钮点击事件"""
        
        if button in '0123456789.':
            # 数字或小数点
            if self.should_reset_display:
                self.display_var.set("")
                self.should_reset_display = False
            
            current = self.display_var.get()
            if current == "0" and button != ".":
                self.display_var.set(button)
            else:
                self.display_var.set(current + button)
        
        elif button in '+-*/':
            # 运算符
            self.previous_number = self.display_var.get()
            self.operation = button
            self.should_reset_display = True
        
        elif button == '=':
            # 等于
            self.calculate()
    
    def calculate(self):
        """计算"""
        try:
            num1 = float(self.previous_number)
            num2 = float(self.display_var.get())
            
            if self.operation == '+':
                result = num1 + num2
            elif self.operation == '-':
                result = num1 - num2
            elif self.operation == '*':
                result = num1 * num2
            elif self.operation == '/':
                if num2 == 0:
                    self.display_var.set("Error")
                    return
                result = num1 / num2
            
            # 显示结果
            if result.is_integer():
                self.display_var.set(str(int(result)))
            else:
                self.display_var.set(str(result))
            
            self.should_reset_display = True
        
        except Exception as e:
            self.display_var.set("Error")
            self.should_reset_display = True
    
    def clear(self):
        """清除"""
        self.display_var.set("0")
        self.current_number = ""
        self.previous_number = ""
        self.operation = ""
        self.should_reset_display = False


def main():
    """主函数"""
    print("🚀 计算器 app 启动中...")
    
    root = tk.Tk()
    app = CalculatorApp(root)
    
    print("✅ 计算器 app 已启动！")
    print("功能：加减乘除")
    print("界面：GUI 界面")
    print("\n使用方法：")
    print("1. 点击数字输入")
    print("2. 点击运算符（+ - * /）")
    print("3. 点击 = 计算结果")
    print("4. 点击 C 清除")
    
    root.mainloop()


if __name__ == "__main__":
    main()
