
from flask import Flask, request, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from models import db, User, Task
from functools import wraps

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'dev-secret'

db.init_app(app)
Migrate(app, db)
bcrypt = Bcrypt(app)

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return {"error": "Unauthorized"}, 401
        return fn(*args, **kwargs)
    return wrapper

@app.post("/signup")
def signup():
    data = request.json
    pw_hash = bcrypt.generate_password_hash(data["password"]).decode("utf-8")
    user = User(username=data["username"], password_hash=pw_hash)
    db.session.add(user)
    db.session.commit()
    session["user_id"] = user.id
    return user.to_dict(), 201

@app.post("/login")
def login():
    data = request.json
    user = User.query.filter_by(username=data["username"]).first()
    if user and bcrypt.check_password_hash(user.password_hash, data["password"]):
        session["user_id"] = user.id
        return user.to_dict(), 200
    return {"error": "Invalid credentials"}, 401

@app.delete("/logout")
def logout():
    session.clear()
    return {}, 204

@app.get("/me")
def me():
    uid = session.get("user_id")
    if not uid:
        return {}, 401
    return User.query.get(uid).to_dict()

@app.get("/tasks")
@login_required
def tasks_index():
    uid = session["user_id"]
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 5))
    pagination = Task.query.filter_by(user_id=uid).paginate(page=page, per_page=per_page)
    return {
        "tasks": [t.to_dict() for t in pagination.items],
        "total": pagination.total
    }

@app.post("/tasks")
@login_required
def tasks_create():
    data = request.json
    task = Task(
        title=data["title"],
        description=data.get("description"),
        user_id=session["user_id"]
    )
    db.session.add(task)
    db.session.commit()
    return task.to_dict(), 201

@app.patch("/tasks/<int:id>")
@login_required
def tasks_update(id):
    task = Task.query.get_or_404(id)
    if task.user_id != session["user_id"]:
        return {"error": "Forbidden"}, 403
    data = request.json
    task.title = data.get("title", task.title)
    task.description = data.get("description", task.description)
    db.session.commit()
    return task.to_dict()

@app.delete("/tasks/<int:id>")
@login_required
def tasks_delete(id):
    task = Task.query.get_or_404(id)
    if task.user_id != session["user_id"]:
        return {"error": "Forbidden"}, 403
    db.session.delete(task)
    db.session.commit()
    return {}, 204

if __name__ == "__main__":
    app.run(debug=True)
