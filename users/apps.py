from django.apps import AppConfig
from django.db.models.signals import post_migrate

class UsersConfig(AppConfig):
    name = 'users'
    # this populates the db with organizations and groups (runs each time we migrate the database)
    def ready(self):
        from .signals import populate_models
        post_migrate.connect(populate_models, sender=self)