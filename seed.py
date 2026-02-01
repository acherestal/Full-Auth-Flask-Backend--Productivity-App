
from app import app
from models import db, User, Task
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt(app)

with app.app_context():
    db.drop_all()
    db.create_all()

    u = User(username="demo", password_hash=bcrypt.generate_password_hash("password").decode())
    db.session.add(u)
    db.session.commit()

    t1 = Task(title="First Task", description="Seeded task", user_id=u.id)
    db.session.add(t1)
    db.session.commit()
