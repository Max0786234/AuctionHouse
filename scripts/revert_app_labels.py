from django.db import connection

with connection.cursor() as cur:
    print('Reverting django_migrations to app="auction"...')
    cur.execute("UPDATE django_migrations SET app = 'auction' WHERE app = 'auctions';")
    print('Updated django_migrations rows:', cur.rowcount)

    print('Reverting django_content_type to app_label="auction"...')
    cur.execute("UPDATE django_content_type SET app_label = 'auction' WHERE app_label = 'auctions';")
    print('Updated django_content_type rows:', cur.rowcount)

print('Done. Run `manage.py check` and `verify_workflow.py` to confirm.')
