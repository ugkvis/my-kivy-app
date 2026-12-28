# DIAGNOSTIC_MARKER_V9
import sys
import threading
import traceback

from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label

from kivymd.app import MDApp

_lines = []
_label = None
_header = None
_content = None

BLACK = (0, 0, 0, 1)
RED = (0.75, 0, 0, 1)
GREEN = (0, 0.5, 0, 1)


def add_line(text, color=None):
    """Цвет важен: ПАДЕНИЕ — красным, шаги — чёрным, итог — зелёным."""
    _lines.append((text, color))
    if _label is not None:
        _label.text = "\n".join(t for t, c in _lines)


def toast(msg):
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Toast = autoclass("android.widget.Toast")
        Toast.makeText(PythonActivity.mActivity, msg, 1).show()
        add_line("toast ok: " + msg)
    except Exception as e:
        add_line("toast FAIL: " + repr(e), RED)


def _hook(t, v, tb):
    add_line("!!! НЕПЕРЕХВАЧЕННОЕ ИСКЛЮЧЕНИЕ:\n" +
             "".join(traceback.format_exception(t, v, tb)), RED)


sys.excepthook = _hook
threading.excepthook = lambda args: _hook(
    args.exc_type, args.exc_value, args.exc_traceback)


def show(widget, note):
    _content.clear_widgets()
    _content.add_widget(widget)
    add_line(">>> " + note, GREEN)


class DiagApp(MDApp):
    def build(self):
        global _label, _header, _content
        add_line("=== СТАРТ V9 ===")

        root = BoxLayout(orientation="vertical")

        _header = Label(text="загрузка...", color=RED,
                        size_hint_y=None, height=40, font_size=18)
        root.add_widget(_header)

        log_scroll = ScrollView(size_hint_y=0.5)
        grid = GridLayout(cols=1, size_hint_y=None, padding=8, spacing=4)
        grid.bind(minimum_height=grid.setter("height"))
        _label = Label(text="", color=BLACK, size_hint_y=None,
                       halign="left", valign="top", font_size=15)
        _label.bind(width=lambda inst, w:
                    inst.setter("text_size")(inst, (w, None)))
        _label.bind(texture_size=lambda inst, s:
                    setattr(inst, "height", s[1]))
        grid.add_widget(_label)
        log_scroll.add_widget(grid)
        root.add_widget(log_scroll)

        _content = BoxLayout(size_hint_y=0.5)
        root.add_widget(_content)

        Clock.schedule_interval(self._hb, 2)
        Clock.schedule_once(self._s0, 1)
        return root

    def _hb(self, dt):
        import time
        _header.text = "жив, t+{}с".format(int(time.monotonic()) % 100000)
        return True

    def _s0(self, dt):
        import kivy
        import kivymd
        add_line("Kivy " + kivy.__version__ +
                 " / KivyMD " + kivymd.__version__)
        toast("V9: тост должен всплыть")
        Clock.schedule_once(self._s1, 0.5)

    def _s1(self, dt):
        try:
            from kivymd.uix.label import MDLabel
            show(MDLabel(text="MDLabel OK", halign="center",
                         theme_text_color="Primary"),
                 "MDLabel OK")
            Clock.schedule_once(self._s2, 2)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 1 (MDLabel):\n" +
                     traceback.format_exc(), RED)

    def _s2(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            sm = MDScreenManager()
            show(sm, "MDScreenManager OK")
            Clock.schedule_once(self._s3, 2)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 2 (MDScreenManager):\n" +
                     traceback.format_exc(), RED)

    def _s3(self, dt):
        try:
            from login_screen import LoginScreen
            scr = LoginScreen(name="login_screen")
            show(scr, "LoginScreen создан и показан")
            Clock.schedule_once(self._s4, 3)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 3 (LoginScreen):\n" +
                     traceback.format_exc(), RED)

    def _s4(self, dt):
        try:
            from home_screen import HomeScreen
            scr = HomeScreen(name="home_screen")
            show(scr, "HomeScreen создан и показан")
            Clock.schedule_once(self._s5, 3)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 4 (HomeScreen):\n" +
                     traceback.format_exc(), RED)

    def _s5(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            from login_screen import LoginScreen
            from home_screen import HomeScreen
            sm = MDScreenManager()
            sm.add_widget(LoginScreen(name="login_screen"))
            sm.add_widget(HomeScreen(name="home_screen"))
            sm.current = "login_screen"
            show(sm, "ПОЛНОЕ ПРИЛОЖЕНИЕ ЗАПУЩЕНО")
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 5 (полное приложение):\n" +
                     traceback.format_exc(), RED)


DiagApp().run()
