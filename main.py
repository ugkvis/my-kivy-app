# main.py — production, чистая версия
import sys
import threading
import traceback

from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager

from home_screen import HomeScreen
from login_screen import LoginScreen


def _show_error(error_text):
    """Аварийный экран: traceback вместо белого экрана."""
    from kivy.app import App
    from kivy.core.window import Window
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.gridlayout import GridLayout
    from kivy.uix.label import Label

    Window.clearcolor = (1, 1, 1, 1)

    class CrashApp(App):
        def build(self):
            scroll = ScrollView()
            grid = GridLayout(cols=1, size_hint_y=None,
                              padding=20, spacing=10)
            grid.bind(minimum_height=grid.setter("height"))
            lbl = Label(text=error_text, color=(0.7, 0, 0, 1),
                        size_hint_y=None, halign="left", valign="top")
            lbl.bind(width=lambda inst, w:
                     inst.setter("text_size")(inst, (w, None)))
            lbl.bind(texture_size=lambda inst, s:
                     setattr(inst, "height", s[1]))
            grid.add_widget(lbl)
            scroll.add_widget(grid)
            return scroll

    CrashApp().run()


def _hook(t, v, tb):
    traceback.print_exception(t, v, tb)


sys.excepthook = _hook
threading.excepthook = lambda args: _hook(
    args.exc_type, args.exc_value, args.exc_traceback)


class MainApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Indigo"
        self.theme_cls.theme_style = "Light"

        sm = MDScreenManager()
        sm.add_widget(LoginScreen(name="login_screen"))
        sm.add_widget(HomeScreen(name="home_screen"))
        return sm


if __name__ == "__main__":
    try:
        MainApp().run()
    except Exception:
        _show_error(traceback.format_exc())
