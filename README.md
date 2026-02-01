
# Productivity App Backend (Flask)

## Description
A secure Flask API with session-based authentication and user-owned tasks.

## Setup
pipenv install
pipenv shell
flask db upgrade
python seed.py

## Run
python app.py

## Auth Routes
POST /signup
POST /login
DELETE /logout
GET /me

## Task Routes (Protected)
GET /tasks?page=&per_page=
POST /tasks
PATCH /tasks/<id>
DELETE /tasks/<id>
