import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Crea el administrador inicial de Render sin cambiar una cuenta existente."

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")
        if not username and not password:
            return
        if not username or not password:
            raise CommandError("Configura el usuario y la contraseña del administrador inicial.")

        users = get_user_model().objects
        existing = users.filter(username=username).first()
        if existing is not None:
            if not (existing.is_active and existing.is_staff and existing.is_superuser):
                raise CommandError("La cuenta configurada existe, pero no es un administrador activo.")
            return

        users.create_superuser(
            username=username,
            email=os.environ.get("DJANGO_SUPERUSER_EMAIL", ""),
            password=password,
        )
        self.stdout.write(self.style.SUCCESS("Administrador inicial creado."))
