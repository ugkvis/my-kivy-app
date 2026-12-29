# main.py — production
import os
import sys
import threading
import traceback

from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager


def _show_error(error_text):
    """Аварийный экран: traceback вместо вылета."""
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
    sys.exit(0)


def _hook(t, v, tb):
    traceback.print_exception(t, v, tb)


sys.excepthook = _hook
threading.excepthook = lambda args: _hook(
    args.exc_type, args.exc_value, args.exc_traceback)


# Загрузка kv теперь ТОЖЕ под защитой: любая ошибка разметки
# покажется на аварийном экране, а не приведёт к молчаливому вылету.
try:
    for kv in ("LoginScreen.kv", "HomeScreen.kv"):
        if os.path.exists(kv):
            Builder.load_file(kv)
        else:
            print("KV НЕ НАЙДЕН:", kv)
except Exception:
    _show_error("ОШИБКА ЗАГРУЗКИ KV:\n\n" + traceback.format_exc())


class MainApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Indigo"
        self.theme_cls.theme_style = "Light"

        from home_screen import HomeScreen
        from login_screen import LoginScreen

        sm = MDScreenManager()
        sm.add_widget(LoginScreen(name="login_screen"))
        sm.add_widget(HomeScreen(name="home_screen"))
        return sm


try:
    MainApp().run()
except Exception:
    _show_error("ОШИБКА ПРИЛОЖЕНИЯ:\n\n" + traceback.format_exc())
