# DIAGNOSTIC_MARKER_V7
import sys
import threading
import traceback

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label

Window.clearcolor = (1, 0, 0, 1)

_lines = []
_label = None
_header = None
_content = None


def add_line(text):
    _lines.append(text)
    full = "\n".join(_lines)
    if _label is not None:
        _label.text = full
    print("DIAG:", text.replace("\n", " | "))


def toast(msg):
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Toast = autoclass("android.widget.Toast")
        context = PythonActivity.mActivity
        if context is None:
            context = PythonActivity.mSomeActivity
        Toast.makeText(context, msg, Toast.LENGTH_LONG).show()
        add_line("toast ok")
    except Exception as e:
        # Сбой тоста больше не теряется — попадает в экранный журнал
        add_line("toast FAIL: " + repr(e))


def _hook(t, v, tb):
    add_line("!!! НЕПЕРЕХВАЧЕННОЕ ИСКЛЮЧЕНИЕ:\n" +
             "".join(traceback.format_exception(t, v, tb)))


sys.excepthook = _hook
threading.excepthook = lambda args: _hook(
    args.exc_type, args.exc_value, args.exc_traceback)


def show(widget, note):
    _content.clear_widgets()
    _content.add_widget(widget)
    add_line(">>> " + note)


class DiagApp(App):
    def build(self):
        global _label, _header, _content
        add_line("=== СТАРТ V7.1 ===")

        root = BoxLayout(orientation="vertical")

        _header = Label(text="загрузка...", color=(1, 1, 0, 1),
                        size_hint_y=None, height=40, font_size=16)
        root.add_widget(_header)

        log_scroll = ScrollView(size_hint_y=0.45)
        grid = GridLayout(cols=1, size_hint_y=None, padding=8, spacing=4)
        grid.bind(minimum_height=grid.setter("height"))
        _label = Label(text="", color=(1, 1, 1, 1), size_hint_y=None,
                       halign="left", valign="top", font_size=13)
        _label.bind(width=lambda inst, w:
                    inst.setter("text_size")(inst, (w, None)))
        _label.bind(texture_size=lambda inst, s:
                    setattr(inst, "height", s[1]))
        grid.add_widget(_label)
        log_scroll.add_widget(grid)
        root.add_widget(log_scroll)

        _content = BoxLayout(size_hint_y=0.55)
        root.add_widget(_content)

        Clock.schedule_interval(self._hb, 2)
        Clock.schedule_once(self._s0, 1)
        return root

    def _hb(self, dt):
        import time
        _header.text = "жив, t+{}с".format(int(time.monotonic()))
        return True

    def _s0(self, dt):
        import kivy
        import kivymd
        add_line("Kivy " + kivy.__version__ +
                 " / KivyMD " + kivymd.__version__)
        toast("проверка тоста")
        Clock.schedule_once(self._s1, 0.5)

    def _s1(self, dt):
        try:
            from kivymd.uix.label import MDLabel
            show(MDLabel(text="MDLabel OK", halign="center"),
                 "MDLabel OK")
            Clock.schedule_once(self._s2, 2)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 1 (MDLabel):\n" +
                     traceback.format_exc())

    def _s2(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            sm = MDScreenManager()
            show(sm, "MDScreenManager OK")
            Clock.schedule_once(self._s3, 2)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 2 (MDScreenManager):\n" +
                     traceback.format_exc())

    def _s3(self, dt):
        try:
            from login_screen import LoginScreen
            scr = LoginScreen(name="login_screen")
            show(scr, "LoginScreen создан и показан")
            Clock.schedule_once(self._s4, 3)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 3 (LoginScreen):\n" +
                     traceback.format_exc())

    def _s4(self, dt):
        try:
            from home_screen import HomeScreen
            scr = HomeScreen(name="home_screen")
            show(scr, "HomeScreen создан и показан")
            Clock.schedule_once(self._s5, 3)
        except Exception:
            add_line("!!! ПАДЕНИЕ на шаге 4 (HomeScreen):\n" +
                     traceback.format_exc())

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
                     traceback.format_exc())


try:
    DiagApp().run()
    add_line("run() завершён штатно")
except Exception:
    add_line("!!! ОШИБКА в run():\n" + traceback.format_exc())
