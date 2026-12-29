from kivymd.uix.screen import MDScreen


class HomeScreen(MDScreen):
    def set_user_email(self, email):
        self.ids.welcome_label.text = f"Wishing you a happy upcoming New Year, {email}"

    def logout(self):
        self.manager.transition.direction = "right"
        self.manager.current = "login_screen"