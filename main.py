from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

from engine import calculate, differentiate, integrate, solve_equation, electrical


class CalculatorRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(12), spacing=dp(8), **kwargs)
        Window.clearcolor = (0.055, 0.075, 0.12, 1)
        heading = Label(
            text="[b]ENGINEERING AI CALCULATOR[/b]\\n[color=9DB7D8]Mathematics • Science • Engineering[/color]",
            markup=True, size_hint_y=None, height=dp(66), font_size="19sp"
        )
        self.add_widget(heading)
        self.mode = "calculate"
        mode_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(5))
        modes = [("Calculate", "calculate"), ("d / dx", "differentiate"),
                 ("∫ dx", "integrate"), ("Solve", "solve"), ("Electrical", "electrical")]
        for caption, mode in modes:
            b = Button(text=caption, font_size="12sp")
            b.bind(on_release=lambda _b, m=mode: self.set_mode(m))
            mode_row.add_widget(b)
        self.add_widget(mode_row)
        self.instruction = Label(text="Enter a mathematical expression",
            size_hint_y=None, height=dp(28), font_size="13sp", color=(0.78, 0.85, 0.95, 1))
        self.add_widget(self.instruction)
        self.expression = TextInput(hint_text="Example: sin(pi/4) + 2^3",
            multiline=False, size_hint_y=None, height=dp(52), font_size="17sp", padding=dp(12))
        self.add_widget(self.expression)
        self.variable = TextInput(hint_text="Variable (default: x) / Electrical inputs: V, I, R, P",
            multiline=False, size_hint_y=None, height=dp(45), font_size="14sp")
        self.add_widget(self.variable)
        actions = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        run_btn = Button(text="ANALYZE", bold=True, background_color=(0.12, 0.42, 0.78, 1))
        run_btn.bind(on_release=self.run_analysis)
        clear_btn = Button(text="CLEAR", size_hint_x=0.32)
        clear_btn.bind(on_release=self.clear)
        actions.add_widget(run_btn); actions.add_widget(clear_btn); self.add_widget(actions)
        self.result_title = Label(text="[b]RESULT & WORKING[/b]", markup=True,
            size_hint_y=None, height=dp(32), halign="left", valign="middle")
        self.result_title.bind(size=lambda obj, val: setattr(obj, "text_size", val))
        self.add_widget(self.result_title)
        scroll = ScrollView()
        self.output = Label(text="Choose a tool above, enter a value, then tap ANALYZE.",
            markup=True, size_hint_y=None, halign="left", valign="top",
            color=(0.9, 0.93, 0.98, 1), font_size="15sp")
        self.output.bind(texture_size=self.output.setter("size"))
        self.output.text_size = (Window.width - dp(40), None)
        scroll.add_widget(self.output); self.add_widget(scroll)
        self.set_mode("calculate")

    def set_mode(self, mode):
        self.mode = mode
        prompts = {
            "calculate": ("Enter expression", "Example: sqrt(25) + sin(pi/2)", "Variable (optional)"),
            "differentiate": ("Differentiate with respect to x", "Example: x^3 + 2*x", "Variable (default: x)"),
            "integrate": ("Integrate with respect to x", "Example: 3*x^2 + 2", "Variable (default: x)"),
            "solve": ("Solve equation = 0", "Example: x^2 - 5*x + 6", "Variable (default: x)"),
            "electrical": ("Electrical calculation", "Enter V=12, I=2, R=6 or P=24, V=12", "Use comma-separated name=value pairs"),
        }
        title, hint, varhint = prompts[mode]
        self.instruction.text = title; self.expression.hint_text = hint; self.variable.hint_text = varhint

    def run_analysis(self, *_):
        expr = self.expression.text.strip()
        var = self.variable.text.strip() or "x"
        if not expr:
            self.show("[color=FF7777]Please enter an expression or values.[/color]"); return
        try:
            if self.mode == "calculate": result = calculate(expr)
            elif self.mode == "differentiate": result = differentiate(expr, var)
            elif self.mode == "integrate": result = integrate(expr, var)
            elif self.mode == "solve": result = solve_equation(expr, var)
            else: result = electrical(expr)
            self.show(result)
        except Exception as exc:
            self.show("[color=FF7777]Could not calculate this input.[/color]\\nCheck the expression and try again.\\n\\nDetails: " + str(exc))

    def show(self, text):
        self.output.text = str(text); self.output.texture_update()
        self.output.height = max(self.output.texture_size[1] + dp(24), dp(120))
        self.output.text_size = (Window.width - dp(40), None)

    def clear(self, *_):
        self.expression.text = ""; self.variable.text = ""
        self.show("Enter a new expression to begin.")


class EngineeringCalculatorApp(App):
    title = "Engineering AI Calculator"
    def build(self): return CalculatorRoot()


if __name__ == "__main__":
    EngineeringCalculatorApp().run()
