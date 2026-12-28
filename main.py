# DIAGNOSTIC_MARKER_V5
import faulthandler
import os
import sys
import threading
import time
import traceback

_fault_file = None
_TOAST_OK = False


def toast(msg):
    """Тост — виден даже если рендеринг умер и файл не пишется."""
    global _TOAST_OK
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Toast = autoclass("android.widget.Toast")
        context = PythonActivity.mActivity
        t = Toast.makeText(context, msg, Toast.LENGTH_LONG)
        t.show()
        _TOAST_OK = True
        return True
    except Exception as e:
        print("TOAST FAIL:", e)
        return False


LOGFILES = ("/sdcard/Download/loginapp_diag.txt",
            "/sdcard/loginapp_diag.txt")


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

# --- ШАГ 0: самый первый сигнал. Если его НЕТ — Python не стартовал ---
toast("V5: Python стартовал")

# Права на запись (не критично, если не выйдет)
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
        log("faulthandler включён, файл: " + path)
        break
    except Exception:
        continue

log("=== СТАРТ ДИАГНОСТИКИ V5 ===")
log("Python: " + sys.version.replace("\n", " "))
log("cwd: " + os.getcwd())

# --- ШАГ 1: импорт kivy ---
try:
    import kivy
    log("Kivy: " + kivy.__version__)
    toast("V5: Kivy " + kivy.__version__ + " OK")
except Exception:
    log("ОШИБКА импорта kivy:\n" + traceback.format_exc())
    toast("V5: KIVY FAIL")
    time.sleep(30)
    sys.exit(1)

# --- ШАГ 2: импорт kivymd ---
try:
    import kivymd
    log("KivyMD: " + kivymd.__version__)
    toast("V5: KivyMD " + kivymd.__version__ + " OK")
except Exception:
    log("ОШИБКА импорта kivymd:\n" + traceback.format_exc())
    toast("V5: KIVYMD FAIL")
    time.sleep(30)
    sys.exit(1)

# --- ШАГ 3: создание окна (здесь умирает SDL2, если проблема в нём) ---
try:
    from kivy.core.window import Window
    Window.clearcolor = (1, 0, 0, 1)
    log("Окно создано, clearcolor = красный")
    toast("V5: WINDOW OK, экран должен стать КРАСНЫМ")
except Exception:
    log("ОШИБКА создания окна:\n" + traceback.format_exc())
    toast("V5: WINDOW FAIL")
    time.sleep(30)
    sys.exit(1)

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.label import Label

_beats = [0]


class DiagApp(App):
    def build(self):
        log("build() вызван")
        toast("V5: BUILD OK — если экран красный, всё живо")
        Clock.schedule_interval(self._hb, 2)
        return Label(
            text="RENDER OK",
            color=(1, 1, 1, 1),
            font_size=60,
        )

    def _hb(self, dt):
        _beats[0] += 1
        try:
            w, h = Window.size
        except Exception:
            w = h = -1
        log("ALIVE " + str(_beats[0]) + ", окно " + str(w) + "x" + str(h))
        if _beats[0] == 15:
            toast("V5: процесс жив 30 секунд")
        return True


try:
    DiagApp().run()
    log("run() завершён штатно")
except Exception:
    log("ОШИБКА в run():\n" + traceback.format_exc())
    toast("V5: RUN FAIL")
    time.sleep(30)
