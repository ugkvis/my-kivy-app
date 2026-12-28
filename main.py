# DIAGNOSTIC_MARKER_V3
import faulthandler
import sys
import threading
import traceback

LOG = []
_fault_file = None


def _init_permissions_and_fault_handler():
    """Запрашиваем права и включаем faulthandler: при нативном падении
    (segfault) он допишет стек Python в loginapp_fault.txt."""
    global _fault_file
    try:
        from android.permissions import request_permissions, Permission
        request_permissions([Permission.WRITE_EXTERNAL_STORAGE])
    except Exception:
        pass
    for path in ("/sdcard/Download/loginapp_fault.txt",
                 "/sdcard/loginapp_fault.txt"):
        try:
            _fault_file = open(path, "w", encoding="utf-8")
            faulthandler.enable(_fault_file)
            return
        except Exception:
            continue


_init_permissions_and_fault_handler()


def write_log():
    text = "\n".join(LOG)
    for path in ("/sdcard/Download/loginapp_diag.txt",
                 "/sdcard/loginapp_diag.txt"):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        except Exception:
            pass


def say(msg):
    LOG.append(msg)
    print("DIAG:", msg)
    write_log()


def _hook(t, v, tb):
    say("НЕПЕРЕХВАЧЕННОЕ ИСКЛЮЧЕНИЕ:\n" +
        "".join(traceback.format_exception(t, v, tb)))
    write_log()


sys.excepthook = _hook
threading.excepthook = lambda args: _hook(
    args.exc_type, args.exc_value, args.exc_traceback)

try:
    from kivymd.app import MDApp
except Exception:
    _mdapp_error = traceback.format_exc()
else:
    _mdapp_error = None

if _mdapp_error is not None:
    # KivyMD не импортируется — аварийное окно на чистом Kivy
    from kivy.app import App
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.gridlayout import GridLayout
    from kivy.uix.label import Label
    from kivy.core.window import Window

    Window.clearcolor = (1, 1, 1, 1)
    text = "ОШИБКА ИМПОРТА KivyMD:\n\n" + _mdapp_error

    class CrashApp(App):
        def build(self):
            scroll = ScrollView()
            grid = GridLayout(cols=1, size_hint_y=None,
                              padding=20, spacing=10)
            grid.bind(minimum_height=grid.setter("height"))
            lbl = Label(text=text, color=(0.7, 0, 0, 1),
                        size_hint_y=None, halign="left", valign="top")
            lbl.bind(width=lambda inst, w:
                     inst.setter("text_size")(inst, (w, None)))
            lbl.bind(texture_size=lambda inst, s:
                     setattr(inst, "height", s[1]))
            grid.add_widget(lbl)
            scroll.add_widget(grid)
            return scroll

    CrashApp().run()
    write_log()
    sys.exit(1)

# KivyMD живой — идём мелкими шагами, после каждого пишем лог
from kivy.clock import Clock
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.core.window import Window

Window.clearcolor = (1, 1, 1, 1)

_state = {}
_label = None


class DiagApp(MDApp):
    def build(self):
        global _label
        self.scroll = ScrollView()
        grid = GridLayout(cols=1, size_hint_y=None, padding=20, spacing=10)
        grid.bind(minimum_height=grid.setter("height"))
        _label = Label(text="Диагностика запущена...",
                       color=(0, 0, 0, 1), size_hint_y=None,
                       halign="left", valign="top")
        _label.bind(width=lambda inst, w:
                    inst.setter("text_size")(inst, (w, None)))
        _label.bind(texture_size=lambda inst, s:
                    setattr(inst, "height", s[1]))
        grid.add_widget(_label)
        self.scroll.add_widget(grid)
        Clock.schedule_once(self._step1, 1)
        return self.scroll

    def _fail(self, where):
        say("ОШИБКА на шаге " + where + ":\n\n" + traceback.format_exc())
        write_log()

    def _step1(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            say("1/5: kivymd импортирован — Python жив")
            Clock.schedule_once(self._step2, 0.5)
        except Exception:
            self._fail("1: импорт kivymd.uix")

    def _step2(self, dt):
        try:
            from home_screen import HomeScreen
            from login_screen import LoginScreen
            _state["HomeScreen"] = HomeScreen
            _state["LoginScreen"] = LoginScreen
            say("2/5: экраны приложения импортированы")
            Clock.schedule_once(self._step3a, 0.5)
        except Exception:
            self._fail("2: импорт экранов приложения")

    def _step3a(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            _state["sm"] = MDScreenManager()
            say("3a/5: MDScreenManager создан")
            Clock.schedule_once(self._step3b, 0.5)
        except Exception:
            self._fail("3a: создание MDScreenManager")

    def _step3b(self, dt):
        try:
            LoginScreen = _state["LoginScreen"]
            _state["login"] = LoginScreen(name="login_screen")
            say("3b/5: LoginScreen создан")
            Clock.schedule_once(self._step3c, 0.5)
        except Exception:
            self._fail("3b: создание LoginScreen (kv-разметка логина)")

    def _step3c(self, dt):
        try:
            HomeScreen = _state["HomeScreen"]
            _state["home"] = HomeScreen(name="home_screen")
            say("3c/5: HomeScreen создан")
            Clock.schedule_once(self._step3d, 0.5)
        except Exception:
            self._fail("3c: создание HomeScreen (kv-разметка дома)")

    def _step3d(self, dt):
        try:
            sm = _state["sm"]
            sm.add_widget(_state["login"])
            sm.add_widget(_state["home"])
            sm.current = "login_screen"
            self.scroll.clear_widgets()
            self.scroll.add_widget(sm)
            say("4/5: экраны добавлены — приложение запущено")
            say("ГОТОВО: если вы это читаете, всё работает")
            write_log()
        except Exception:
            self._fail("3d: добавление экранов в менеджер")


DiagApp().run()
