from flask import Flask, render_template
from application.database import db

app = Flask(__name__)
app.config.from_object('application.config.Config')

db.init_app(app)

with app.app_context():
    from application.models import *
    db.create_all()
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=True)
 