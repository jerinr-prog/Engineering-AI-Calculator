from kivy.app import App
import os
import traceback
from datetime import datetime
from kivy.animation import Animation
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.properties import ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle

from engine import calculate, differentiate, integrate, solve_equation, electrical
from history_store import CalculationHistory


BG = (0.035, 0.055, 0.09, 1)
PANEL = (0.075, 0.105, 0.16, 1)
PANEL_ALT = (0.095, 0.135, 0.20, 1)
ACCENT = (0.20, 0.55, 0.98, 1)
TEXT = (0.91, 0.95, 1, 1)
MUTED = (0.56, 0.66, 0.79, 1)
GREEN = (0.30, 0.82, 0.63, 1)
RED = (1, 0.40, 0.43, 1)


class Surface(BoxLayout):
    color = ListProperty(PANEL)

    def __init__(self, radius=18, **kwargs):
        super().__init__(**kwargs)
        self.radius = dp(radius)
        with self.canvas.before:
            self._color = Color(*self.color)
            self._shape = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
        self.bind(pos=self._redraw, size=self._redraw, color=self._set_color)

    def _redraw(self, *_):
        self._shape.pos = self.pos
        self._shape.size = self.size

    def _set_color(self, *_):
        self._color.rgba = self.color


class CalcActionButton(Button):
    accent = ListProperty(ACCENT)

    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("color", TEXT)
        kwargs.setdefault("bold", True)
        super().__init__(**kwargs)
        with self.canvas.before:
            self._bg_color = Color(*self.accent)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(13)])
        self.bind(pos=self._redraw, size=self._redraw, accent=self._set_accent)
        self.bind(on_press=self._press, on_release=self._release)

    def _redraw(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size

    def _set_accent(self, *_):
        self._bg_color.rgba = self.accent

    def _press(self, *_):
        Animation(opacity=0.78, duration=0.07).start(self)

    def _release(self, *_):
        Animation(opacity=1, duration=0.12).start(self)


class CalculatorRoot(BoxLayout):
    MODES = [
        ("Basic", "calculate"), ("Derivative", "differentiate"),
        ("Integral", "integrate"), ("Equation", "solve"),
        ("Electrical", "electrical")
    ]

    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(15), spacing=dp(12), **kwargs)
        Window.clearcolor = BG
        self.mode = "calculate"
        self.angle_unit = "rad"
        self._build_header()
        self._build_mode_bar()
        self._build_workspace()
        self._build_footer()
        self.set_mode("calculate")

    def _build_header(self):
        header = BoxLayout(size_hint_y=None, height=dp(66), spacing=dp(10))
        brand = BoxLayout(orientation="vertical", spacing=dp(2))
        brand.add_widget(Label(text="[b]ENGINEERING[/b] [color=58A6FF]AI[/color]",
            markup=True, color=TEXT, font_size=sp(20), halign="left", valign="bottom",
            size_hint_y=0.58, text_size=(None, None)))
        brand.add_widget(Label(text="CALCULATOR  •  MATHEMATICS & ELECTRICAL",
            color=MUTED, font_size=sp(9), halign="left", valign="top", size_hint_y=0.42))
        header.add_widget(brand)
        badge = Surface(size_hint=(None, None), size=(dp(82), dp(30)), radius=14,
                        color=(0.08, 0.20, 0.25, 1), pos_hint={"center_y": 0.5})
        badge.add_widget(Label(text="OFFLINE", color=GREEN, bold=True, font_size=sp(11)))
        header.add_widget(badge)
        self.add_widget(header)

    def _build_mode_bar(self):
        scroller = ScrollView(size_hint_y=None, height=dp(48), do_scroll_x=True,
                              do_scroll_y=False, bar_width=0)
        self.mode_row = BoxLayout(size_hint_x=None, size_hint_y=1, spacing=dp(7))
        self.mode_row.bind(minimum_width=self.mode_row.setter("width"))
        self.mode_buttons = {}
        for caption, mode in self.MODES:
            button = CalcActionButton(text=caption, size_hint=(None, 1), width=dp(112),
                                  font_size=sp(12), accent=PANEL_ALT)
            button.bind(on_release=lambda _b, m=mode: self.set_mode(m))
            self.mode_buttons[mode] = button
            self.mode_row.add_widget(button)
        scroller.add_widget(self.mode_row)
        self.add_widget(scroller)

    def _build_workspace(self):
        self.workspace_scroll = ScrollView(
            do_scroll_x=False, do_scroll_y=True, bar_width=dp(3),
            scroll_type=["bars", "content"])
        self.workspace = BoxLayout(
            orientation="vertical", spacing=dp(10),
            size_hint=(1, None))
        self.workspace.bind(minimum_height=self.workspace.setter("height"))
        self.workspace_scroll.add_widget(self.workspace)
        self.add_widget(self.workspace_scroll)

    def _build_footer(self):
        footer = BoxLayout(size_hint_y=None, height=dp(25))
        footer.add_widget(Label(text="Built for accurate learning • Verify critical engineering results",
            color=(0.43, 0.53, 0.66, 1), font_size=sp(9), halign="center"))
        self.add_widget(footer)

    def _make_label(self, text, size=13, color=TEXT, bold=False, height=None):
        label = Label(text=text, color=color, bold=bold, font_size=sp(size),
                      halign="left", valign="middle", size_hint_y=None)
        if height is not None:
            label.height = dp(height)
        label.bind(size=lambda obj, val: setattr(obj, "text_size", (val[0], None)))
        return label

    def set_mode(self, mode):
        self.mode = mode
        for key, button in self.mode_buttons.items():
            button.accent = ACCENT if key == mode else PANEL_ALT
        for child in list(self.workspace.children):
            self.workspace.remove_widget(child)

        prompts = {
            "calculate": ("Scientific calculation", "sin(pi/4) + 2^3", "Optional variable"),
            "differentiate": ("Differentiate a function", "x^3 + 2*x", "Variable (default x)"),
            "integrate": ("Integrate a function", "3*x^2 + 2", "Variable (default x)"),
            "solve": ("Solve an equation equal to zero", "x^2 - 5*x + 6", "Variable (default x)"),
            "electrical": ("DC electrical analysis", "V=12, I=2", "Comma-separated name=value inputs")
        }
        title, hint, var_hint = prompts[mode]
        self.workspace.add_widget(self._make_label(title, 18, TEXT, True, 31))

        input_card = Surface(orientation="vertical", padding=dp(13), spacing=dp(9),
                             size_hint_y=None, height=dp(150), color=PANEL)
        input_card.add_widget(self._make_label("INPUT", 10, MUTED, True, 18))
        self.expression = TextInput(
            hint_text=hint, multiline=False, size_hint_y=None, height=dp(48),
            font_size=sp(16), foreground_color=TEXT, hint_text_color=MUTED,
            cursor_color=ACCENT, background_normal="", background_active="",
            background_color=(0.035, 0.06, 0.10, 1), padding=[dp(12), dp(12), dp(12), dp(10)])
        self.expression.bind(on_text_validate=self.run_analysis)
        input_card.add_widget(self.expression)
        self.variable = TextInput(
            hint_text=var_hint, multiline=False, size_hint_y=None, height=dp(38),
            font_size=sp(12), foreground_color=TEXT, hint_text_color=MUTED,
            cursor_color=ACCENT, background_normal="", background_active="",
            background_color=(0.035, 0.06, 0.10, 1), padding=[dp(10), dp(9), dp(10), dp(8)])
        input_card.add_widget(self.variable)
        self.workspace.add_widget(input_card)

        actions = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(9))
        if mode == "calculate":
            self.angle_button = CalcActionButton(text=self.angle_unit.upper(), font_size=sp(11), accent=PANEL_ALT,
                                                 size_hint_x=0.25)
            self.angle_button.bind(on_release=self.toggle_angle_unit)
            actions.add_widget(self.angle_button)
        run_btn = CalcActionButton(text="RUN ANALYSIS  →", font_size=sp(13), accent=ACCENT)
        run_btn.bind(on_release=self.run_analysis)
        clear_btn = CalcActionButton(text="CLEAR", font_size=sp(12), accent=PANEL_ALT,
                                 size_hint_x=0.34)
        clear_btn.bind(on_release=self.clear)
        actions.add_widget(run_btn)
        actions.add_widget(clear_btn)
        self.workspace.add_widget(actions)

        result_head = BoxLayout(size_hint_y=None, height=dp(27), spacing=dp(6))
        result_head.add_widget(self._make_label("RESULT & WORKING", 11, MUTED, True, 27))
        self.status = self._make_label("READY", 9, GREEN, True, 27)
        self.status.halign = "right"
        result_head.add_widget(self.status)
        history_btn = CalcActionButton(text="HISTORY", font_size=sp(9), accent=PANEL_ALT,
                                       size_hint=(None, None), size=(dp(72), dp(25)))
        history_btn.bind(on_release=self.show_history)
        result_head.add_widget(history_btn)
        self.workspace.add_widget(result_head)

        result_card = Surface(orientation="vertical", padding=dp(12), color=PANEL,
                              size_hint_y=None, height=dp(190))
        self.output_scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.output = Label(
            text="Your answer and working will appear here.",
            color=TEXT, font_size=sp(14), halign="left", valign="top",
            size_hint_y=None, markup=False)
        self.output.bind(texture_size=self._resize_output)
        self.output_scroll.bind(width=self._resize_output_width)
        self.output_scroll.add_widget(self.output)
        result_card.add_widget(self.output_scroll)
        self.workspace.add_widget(result_card)
        Animation(opacity=0, duration=0).start(self.workspace)
        Animation(opacity=1, duration=0.18).start(self.workspace)

    def _resize_output(self, *_):
        if not hasattr(self, "output"):
            return
        self.output.text_size = (max(dp(100), self.output_scroll.width - dp(12)), None)
        self.output.height = max(self.output.texture_size[1] + dp(12), dp(70))

    def _resize_output_width(self, *_):
        self._resize_output()

    def toggle_angle_unit(self, *_):
        self.angle_unit = "deg" if self.angle_unit == "rad" else "rad"
        if hasattr(self, "angle_button"):
            self.angle_button.text = self.angle_unit.upper()

    def _history_store(self):
        return CalculationHistory(
            os.path.join(App.get_running_app().user_data_dir, "calculation_history.json"),
            limit=50,
        )

    def _save_history(self, expression, variable, result):
        try:
            self._history_store().add({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "mode": self.mode,
                "expression": expression,
                "variable": variable,
                "angle": self.angle_unit if self.mode == "calculate" else "",
                "result": str(result),
            })
        except Exception:
            # History is optional; storage failure must never block calculation.
            pass

    def show_history(self, *_):
        records = self._history_store().load()
        if not records:
            content_text = "No saved calculations yet. Run a calculation to create history."
        else:
            sections = []
            for item in reversed(records):
                sections.append(
                    f"{item.get('time', '')}  •  {item.get('mode', '').upper()}\\n"
                    f"Input: {item.get('expression', '')}\\n"
                    f"{item.get('result', '')}"
                )
            content_text = "\\n\\n────────────────────\\n\\n".join(sections)

        body = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        content = TextInput(
            text=content_text, readonly=True, multiline=True,
            foreground_color=TEXT, background_color=PANEL,
            cursor_color=ACCENT, font_size=sp(12),
            padding=[dp(12), dp(12), dp(12), dp(12)])
        body.add_widget(content)
        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        clear_btn = CalcActionButton(text="CLEAR HISTORY", font_size=sp(10), accent=(0.55, 0.16, 0.20, 1))
        clear_btn.bind(on_release=self.confirm_clear_history)
        close_btn = CalcActionButton(text="CLOSE", font_size=sp(10), accent=PANEL_ALT)
        actions.add_widget(clear_btn)
        actions.add_widget(close_btn)
        body.add_widget(actions)
        popup = Popup(title="Calculation history", content=body,
                      size_hint=(0.94, 0.80), separator_color=ACCENT)
        close_btn.bind(on_release=popup.dismiss)
        self.history_popup = popup
        popup.open()

    def confirm_clear_history(self, *_):
        body = BoxLayout(orientation="vertical", spacing=dp(14), padding=dp(16))
        body.add_widget(Label(
            text="Delete all saved calculation history?",
            color=TEXT, halign="center", valign="middle"))
        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        cancel_btn = CalcActionButton(text="CANCEL", font_size=sp(11), accent=PANEL_ALT)
        delete_btn = CalcActionButton(text="DELETE", font_size=sp(11), accent=(0.65, 0.18, 0.22, 1))
        actions.add_widget(cancel_btn)
        actions.add_widget(delete_btn)
        body.add_widget(actions)
        popup = Popup(title="Confirm deletion", content=body,
                      size_hint=(0.88, 0.30), separator_color=RED)
        cancel_btn.bind(on_release=popup.dismiss)
        delete_btn.bind(on_release=lambda *_: self.clear_history(popup))
        popup.open()

    def clear_history(self, confirmation_popup):
        try:
            self._history_store().clear()
            if hasattr(self, "history_popup"):
                self.history_popup.dismiss()
            confirmation_popup.dismiss()
            self.show_result("Calculation history cleared.", True)
        except Exception:
            confirmation_popup.dismiss()
            self.show_result("Could not clear calculation history.", False)

    def run_analysis(self, *_):
        expression = self.expression.text.strip()
        variable = self.variable.text.strip() or "x"
        if not expression:
            self.show_result("Enter an expression or electrical values to continue.", False)
            return
        try:
            if self.mode == "calculate":
                result = calculate(expression, self.angle_unit)
            elif self.mode == "differentiate":
                result = differentiate(expression, variable)
            elif self.mode == "integrate":
                result = integrate(expression, variable)
            elif self.mode == "solve":
                result = solve_equation(expression, variable)
            else:
                result = electrical(expression)
            self.show_result(result, True)
            self._save_history(expression, variable, result)
        except (ValueError, TypeError, SyntaxError, ZeroDivisionError, OverflowError) as exc:
            self.show_result("Input error: " + str(exc), False)
        except Exception:
            self.show_result("The calculation could not be completed. Check the input and try again.", False)

    def show_result(self, result, success):
        self.output.text = str(result)
        self.status.text = "COMPLETED" if success else "CHECK INPUT"
        self.status.color = GREEN if success else RED
        self._resize_output()
        self.output_scroll.scroll_y = 1

    def clear(self, *_):
        self.expression.text = ""
        self.variable.text = ""
        self.show_result("Cleared. Enter a new expression to begin.", True)
        self.expression.focus = True


class EngineeringCalculatorApp(App):
    title = "Engineering AI Calculator"

    def build(self):
        try:
            return CalculatorRoot()
        except BaseException:
            details = traceback.format_exc()
            try:
                with open(self.user_data_dir + "/startup_error.txt", "w", encoding="utf-8") as log:
                    log.write(details)
            except Exception:
                pass
            # Keep the process alive and show the startup exception instead of
            # silently returning to the launcher after a Python UI error.
            return Label(
                text="STARTUP ERROR\n\n" + details[-3500:],
                color=(1, 1, 1, 1),
                font_size="12sp",
                halign="left",
                valign="top",
                text_size=(None, None),
            )


if __name__ == "__main__":
    EngineeringCalculatorApp().run()
