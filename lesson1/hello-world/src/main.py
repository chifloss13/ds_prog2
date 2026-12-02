import math
from dataclasses import field

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


# 科学計算用ボタン（追加）
@ft.control
class SciButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_800
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.deg = False  # False: ラジアン / True: 度
        self.reset()
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)
        self.mode_label = ft.Text(value="Rad", color=ft.Colors.WHITE, size=12)

        # 科学計算パネル（最初は非表示）
        self.sci_panel = ft.Column(
            expand=1,
            visible=False,
            controls=[
                ft.Row(controls=[self.sci_btn("sin"), self.sci_btn("cos"), self.sci_btn("tan"), self.sci_btn("π")]),
                ft.Row(controls=[self.sci_btn("asin"), self.sci_btn("acos"), self.sci_btn("atan"), self.sci_btn("e")]),
                ft.Row(controls=[self.sci_btn("sinh"), self.sci_btn("cosh"), self.sci_btn("tanh"), self.sci_btn("Deg/Rad")]),
                ft.Row(controls=[self.sci_btn("ln"), self.sci_btn("log"), self.sci_btn("eˣ"), self.sci_btn("10ˣ")]),
                ft.Row(controls=[self.sci_btn("x²"), self.sci_btn("x³"), self.sci_btn("xʸ"), self.sci_btn("x!")]),
                ft.Row(controls=[self.sci_btn("√"), self.sci_btn("∛"), self.sci_btn("1/x"), self.sci_btn("Rand")]),
            ],
        )

        # 通常の電卓部分
        basic_panel = ft.Column(
            expand=1,
            controls=[
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="0", expand=2, on_click=self.button_clicked),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ],
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text("科学計算", color=ft.Colors.WHITE),
                                ft.Switch(on_change=self.toggle_sci),
                            ]
                        ),
                        self.mode_label,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Row(controls=[self.result], alignment=ft.MainAxisAlignment.END),
                ft.Row(controls=[self.sci_panel, basic_panel], vertical_alignment=ft.CrossAxisAlignment.END),
            ]
        )

    def sci_btn(self, label):
        return SciButton(content=label, on_click=self.button_clicked)

    def toggle_sci(self, e):
        self.sci_panel.visible = e.control.value
        self.width = 720 if e.control.value else 350
        self.update()

    # ---------- ボタンが押された時の処理 ----------
    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        if data == "AC":
            self.result.value = "0"
            self.reset()

        elif self.result.value == "Error":
            return

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if data == "." and not self.new_operand and "." in self.result.value:
                return
            if self.result.value == "0" and data != "." or self.new_operand:
                self.result.value = "0." if data == "." and self.new_operand else data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/", "xʸ"):
            if not self.new_operand:
                self.result.value = self.calculate(
                    self.operand1, float(self.result.value), self.operator
                )
            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)
            self.operator = data
            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data == "%":
            self.result.value = self.format_number(float(self.result.value) / 100)
            self.new_operand = True

        elif data == "+/-":
            value = float(self.result.value)
            if value != 0:
                self.result.value = self.format_number(-value)

        # ----- 科学計算 -----
        elif data in ("π", "e", "Rand"):
            import random

            consts = {"π": math.pi, "e": math.e, "Rand": random.random()}
            self.result.value = self.format_number(consts[data])
            self.new_operand = True

        elif data == "Deg/Rad":
            self.deg = not self.deg
            self.mode_label.value = "Deg" if self.deg else "Rad"

        else:
            self.result.value = self.apply_function(data, float(self.result.value))
            self.new_operand = True

        self.update()

    # ---------- 科学計算：1つの数に作用する関数 ----------
    def apply_function(self, name, x):
        to_rad = math.radians if self.deg else (lambda v: v)
        from_rad = math.degrees if self.deg else (lambda v: v)
        funcs = {
            "sin": lambda v: math.sin(to_rad(v)),
            "cos": lambda v: math.cos(to_rad(v)),
            "tan": lambda v: math.tan(to_rad(v)),
            "asin": lambda v: from_rad(math.asin(v)),
            "acos": lambda v: from_rad(math.acos(v)),
            "atan": lambda v: from_rad(math.atan(v)),
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,
            "ln": math.log,
            "log": math.log10,
            "eˣ": math.exp,
            "10ˣ": lambda v: 10**v,
            "x²": lambda v: v**2,
            "x³": lambda v: v**3,
            "√": math.sqrt,
            "∛": lambda v: math.copysign(abs(v) ** (1 / 3), v),
            "1/x": lambda v: 1 / v,
            "x!": self.factorial,
        }
        try:
            return self.format_number(funcs[name](x))
        except (ValueError, ZeroDivisionError, OverflowError):
            return "Error"

    def factorial(self, x):
        if x < 0 or x != int(x) or x > 170:
            raise ValueError
        return math.factorial(int(x))

    # ---------- 共通処理 ----------
    def format_number(self, num):
        if isinstance(num, float) and (math.isnan(num) or math.isinf(num)):
            return "Error"
        if num % 1 == 0 and abs(num) < 1e15:
            return str(int(num))
        return f"{num:.10g}"

    def calculate(self, operand1, operand2, operator):
        try:
            if operator == "+":
                return self.format_number(operand1 + operand2)
            elif operator == "-":
                return self.format_number(operand1 - operand2)
            elif operator == "*":
                return self.format_number(operand1 * operand2)
            elif operator == "/":
                if operand2 == 0:
                    return "Error"
                return self.format_number(operand1 / operand2)
            elif operator == "xʸ":
                return self.format_number(operand1**operand2)
        except (OverflowError, ZeroDivisionError, ValueError):
            return "Error"
        return "Error"

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"

    calc = CalculatorApp()

    page.add(calc)


if __name__ == "__main__":
    ft.run(main)