from django.apps import AppConfig

def ready(self):
    import accounts.signals.py

class AccountsConfig(AppConfig):
    name = 'accounts'

