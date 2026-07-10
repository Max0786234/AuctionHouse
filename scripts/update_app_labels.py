"""
Update DB stored app labels from 'auction' to 'auctions' in django_migrations and django_content_type.
Run this with: .venv\Scripts\python.exe manage.py shell -c "exec(open('scripts/update_app_labels.py').read())"
"""
from django.db import connection

with connection.cursor() as cur:
    print('Updating django_migrations...')
    cur.execute("UPDATE django_migrations SET app = 'auctions' WHERE app = 'auction';")
    print('Updated django_migrations rows:', cur.rowcount)

    print('Updating django_content_type...')
    cur.execute("UPDATE django_content_type SET app_label = 'auctions' WHERE app_label = 'auction';")
    print('Updated django_content_type rows:', cur.rowcount)

print('Done. Please run `manage.py check` and `manage.py migrate --plan` to inspect remaining actions.')
