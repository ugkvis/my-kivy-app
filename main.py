# DIAGNOSTIC_MARKER_V6
import faulthandler
import os
import sys
import threading
import time
import traceback

_fault_file = None

LOGFILES = ("/sdcard/Download/loginapp_diag.txt",
            "/sdcard/loginapp_diag.txt")


def toast(msg):
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Toast = autoclass("android.widget.Toast")
        t = Toast.makeText(PythonActivity.mActivity, msg, Toast.LENGTH_LONG)
        t.show()
        return True
    except Exception as e:
        print("TOAST FAIL:", e)
        return False


def log(msg):
    stamp = "{:.0f}".format(time.monotonic())
    text = "[t+" + stamp + "s] " + msg
    for path in LOGFILES:
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(text + "\n")
        except Exception:
            pass
    print("DIAG:", text)


def _hook(t, v, tb):
    log("НЕПЕРЕХВАЧЕННОЕ ИСКЛЮЧЕНИЕ:\n" +
        "".join(traceback.format_exception(t, v, tb)))
    toast("CRASH: см. loginapp_diag.txt")


sys.excepthook = _hook
threading.excepthook = lambda args: _hook(
    args.exc_type, args.exc_value, args.exc_traceback)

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
        break
    except Exception:
        continue

log("=== СТАРТ ДИАГНОСТИКИ V6 ===")
toast("V6: Python стартовал")

import kivy
log("Kivy: " + kivy.__version__)
import kivymd
log("KivyMD: " + kivymd.__version__)
toast("V6: Kivy " + kivy.__version__ + " / KivyMD " + kivymd.__version__)

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label

Window.clearcolor = (1, 0, 0, 1)

_box = BoxLayout()
_beats = [0]


def set_root(widget, note):
    """Заменяем содержимое на тестируемый виджет и показываем тост."""
    _box.clear_widgets()
    _box.add_widget(widget)
    toast("V6: " + note)
    log("SET_ROOT: " + note)


class DiagApp(App):
    def build(self):
        Clock.schedule_interval(self._hb, 2)
        Clock.schedule_once(self._s1, 1)
        return _box

    def _hb(self, dt):
        _beats[0] += 1
        log("ALIVE " + str(_beats[0]))
        return True

    def _fail(self, where):
        log("ОШИБКА на " + where + ":\n" + traceback.format_exc())
        toast("V6 FAIL на " + where + " — см. лог")

    # Шаг 1: базовый MD-виджет
    def _s1(self, dt):
        try:
            from kivymd.uix.label import MDLabel
            set_root(MDLabel(text="MDLabel OK", halign="center"),
                     "MDLabel OK")
            Clock.schedule_once(self._s2, 2)
        except Exception:
            self._fail("шаге 1 (MDLabel)")

    # Шаг 2: MDScreenManager
    def _s2(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            sm = MDScreenManager()
            set_root(sm, "MDScreenManager OK")
            Clock.schedule_once(self._s3, 2)
        except Exception:
            self._fail("шаге 2 (MDScreenManager)")

    # Шаг 3: ваш LoginScreen
    def _s3(self, dt):
        try:
            from login_screen import LoginScreen
            scr = LoginScreen(name="login_screen")
            set_root(scr, "LoginScreen создан и показан")
            Clock.schedule_once(self._s4, 3)
        except Exception:
            self._fail("шаге 3 (LoginScreen)")

    # Шаг 4: ваш HomeScreen
    def _s4(self, dt):
        try:
            from home_screen import HomeScreen
            scr = HomeScreen(name="home_screen")
            set_root(scr, "HomeScreen создан и показан")
            Clock.schedule_once(self._s5, 3)
        except Exception:
            self._fail("шаге 4 (HomeScreen)")

    # Шаг 5: настоящий менеджер экранов вашего приложения
    def _s5(self, dt):
        try:
            from kivymd.uix.screenmanager import MDScreenManager
            from login_screen import LoginScreen
            from home_screen import HomeScreen
            sm = MDScreenManager()
            sm.add_widget(LoginScreen(name="login_screen"))
            sm.add_widget(HomeScreen(name="home_screen"))
            sm.current = "login_screen"
            set_root(sm, "ПОЛНОЕ ПРИЛОЖЕНИЕ ЗАПУЩЕНО")
            log("ГОТОВО: полное приложение на экране")
        except Exception:
            self._fail("шаге 5 (полное приложение)")


try:
    DiagApp().run()
    log("run() завершён штатно")
except Exception:
    log("ОШИБКА в run():\n" + traceback.format_exc())
