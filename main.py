from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager

from home_screen import HomeScreen
from login_screen import LoginScreen

class MainApp(MDApp):
    def build(self):
        # Builder.load_file("LoginScreen.kv")  # Удалить
        # Builder.load_file("HomeScreen.kv")   # Удалить
        
        self.theme_cls.primary_palette = "Indigo"
        self.theme_cls.theme_style = "Light"
        
        sm = MDScreenManager()
        sm.add_widget(LoginScreen(name="login_screen"))
        sm.add_widget(HomeScreen(name="home_screen"))
        
        return sm

if __name__ == "__main__":
    MainApp().run()