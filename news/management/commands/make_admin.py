from django.core.management.base import BaseCommand
from news.models import User


class Command(BaseCommand):
    help = 'Делает пользователя администратором'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Ник пользователя для назначения администратором')

    def handle(self, *args, **options):
        username = options['username']
        try:
            user = User.objects.get(username=username)
            user.is_admin = True
            user.save()
            self.stdout.write(
                self.style.SUCCESS(f'Пользователь "{username}" теперь администратор!')
            )
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Пользователь "{username}" не найден!')
            )
