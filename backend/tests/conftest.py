import os, tempfile
tmp = tempfile.mkdtemp()
os.environ.update(SECRET_KEY="test-secret-key-at-least-32-bytes-long", ADMIN_EMAIL="admin@test.in",
                  ADMIN_PASSWORD="test-pass-123", DATABASE_URL=f"sqlite:///{tmp}/t.db", UPLOAD_DIR=f"{tmp}/up")
