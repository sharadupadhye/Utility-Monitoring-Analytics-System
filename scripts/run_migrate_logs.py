import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','utility_data.settings')
import django
django.setup()
from unit3_forms.management.commands.migrate_logs_to_pages import Command
Command().handle()
print('Done')
