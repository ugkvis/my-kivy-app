# DIAGNOSTIC_MARKER_V10
import os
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
BLUE = (0, 0, 0.7, 1)


def add_line(text, color=None):
    _lines.append((text, color))
    if _label is not None:
        _label.text = "\n".join(t for t, c in _lines)


def _hook(t, v, tb):
    add_line("!!! НЕПЕРЕХВАЧЕННОЕ ИСКЛЮЧЕНИЕ:\n" +
             "".join(traceback.format_exception(t, v, tb)), RED)


sys.excepthook = _hook
threading.excepthook = lambda args: _hook(
    args.exc_type, args.exc_value, args.exc_traceback)


def dump_tree(widget, max_lines=35):
    """Возвращает текстовое описание дерева виджетов."""
    out = []

    def walk(w, depth):
        if len(out) >= max_lines:
            out.append("  ... (обрезано)")
            return True
        out.append("  " * depth + w.__class__.__name__ +
                   " size=" + str(w.size) +
                   " size_hint=" + str(w.size_hint) +
                   " pos=" + str(w.pos))
        for ch in w.children:
            if walk(ch, depth + 1):
                return True
        return False

    walk(widget, 0)
    return "\n".join(out)


def show(widget, note):
    _content.clear_widgets()
    _content.add_widget(widget)
    add_line(">>> " + note, GREEN)


class DiagApp(MDApp):
    def build(self):
        global _label, _header, _content
        add_line("=== СТАРТ V10 ===")

        root = BoxLayout(orientation="vertical")

        _header = Label(text="загрузка...", color=RED,
                        size_hint_y=None, height=40, font_size=18)
        root.add_widget(_header)

        log_scroll = ScrollView(size_hint_y=0.55)
        grid = GridLayout(cols=1, size_hint_y=None, padding=8, spacing=4)
        grid.bind(minimum_height=grid.setter("height"))
        _label = Label(text="", color=BLACK, size_hint_y=None,
                       halign="left", valign="top", font_size=14)
        _label.bind(width=lambda inst, w:
                    inst.setter("text_size")(inst, (w, None)))
        _label.bind(texture_size=lambda inst, s:
                    setattr(inst, "height", s[1]))
        grid.add_widget(_label)
        log_scroll.add_widget(grid)
        root.add_widget(log_scroll)

        _content = BoxLayout(size_hint_y=0.45)
        root.add_widget(_content)

        Clock.schedule_once(self._s1, 1)
        return root

    def _fail(self, where):
        add_line("!!! ПАДЕНИЕ на " + where + ":\n" +
                 traceback.format_exc(), RED)

    def _s1(self, dt):
        # Что вообще лежит в пакете: есть ли .kv файлы
        try:
            files = sorted(os.listdir("."))
            kv_files = [f for f in files if f.endswith(".kv")]
            add_line("файлы в корне: " + ", ".join(files[:25]), BLUE)
            add_line(".kv найдено: " +
                     (", ".join(kv_files) if kv_files else "НИ ОДНОГО"),
                     RED if not kv_files else BLUE)
        except Exception:
            self._fail("s1 (список файлов)")
        Clock.schedule_once(self._s2, 1)

    def _s2(self, dt):
        try:
            from login_screen import LoginScreen
            scr = LoginScreen(name="login_screen")
            add_line("LoginScreen создан, детей: " +
                     str(len(scr.children)), BLUE)
            add_line("--- дерево LoginScreen ---", BLUE)
            add_line(dump_tree(scr), BLUE)
            show(scr, "LoginScreen показан")
        except Exception:
            self._fail("s2 (LoginScreen)")
        Clock.schedule_once(self._s3, 2)

    def _s3(self, dt):
        try:
            from home_screen import HomeScreen
            scr = HomeScreen(name="home_screen")
            add_line("HomeScreen создан, детей: " +
                     str(len(scr.children)), BLUE)
            add_line("--- дерево HomeScreen ---", BLUE)
            add_line(dump_tree(scr), BLUE)
            show(scr, "HomeScreen показан")
        except Exception:
            self._fail("s3 (HomeScreen)")
        Clock.schedule_once(self._s4, 2)

    def _s4(self, dt):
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
            self._fail("s4 (полное приложение)")


DiagApp().run()
