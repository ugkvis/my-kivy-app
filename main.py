# DIAGNOSTIC_MARKER_V2
import sys
import threading
import traceback

LOG = []


def write_log():
    """Дублируем диагноз в файл на телефоне (открыть можно без adb)."""
    try:
        from android.permissions import request_permissions, Permission
        request_permissions([Permission.WRITE_EXTERNAL_STORAGE])
    except Exception:
        pass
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
    try:
        _label.text = "\n".join(LOG)
    except Exception:
        pass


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

# KivyMD живой — идём по шагам и показываем прогресс на экране
from kivy.clock import Clock
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.core.window import Window

Window.clearcolor = (1, 1, 1, 1)


class DiagApp(MDApp):
    def build(self):
        self.scroll = ScrollView()
        grid = GridLayout(cols=1, size_hint_y=None, padding=20, spacing=10)
        grid.bind(minimum_height=grid.setter("height"))
        global _label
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
            say("1/3: kivymd импортирован — Python жив")
            Clock.schedule_once(self._step2, 0.5)
        except Exception:
            self._fail("1: импорт kivymd.uix")

    def _step2(self, dt):
        try:
            from home_screen import HomeScreen
            from login_screen import LoginScreen
            say("2/3: экраны приложения импортированы")
            Clock.schedule_once(self._step3, 0.5)
        except Exception:
            self._fail("2: импорт экранов приложения")

    def _step3(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            from home_screen import HomeScreen
            from login_screen import LoginScreen

            sm = MDScreenManager()
            sm.add_widget(LoginScreen(name="login_screen"))
            sm.add_widget(HomeScreen(name="home_screen"))
            self.scroll.clear_widgets()
            self.scroll.add_widget(sm)
            write_log()
        except Exception:
            self._fail("3: создание экранов приложения")


DiagApp().run()
