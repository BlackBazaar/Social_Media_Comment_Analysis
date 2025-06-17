from flask import Flask, url_for, redirect, render_template, flash, session, request, jsonify, send_file
from datetime import timedelta
from flask_sqlalchemy import SQLAlchemy
import threading
import subprocess
import time
import os

app = Flask(__name__)
app.secret_key = "Blackbazaar"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.sqlite3'
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.permanent_session_lifetime = timedelta(minutes=15)

db = SQLAlchemy(app)

class Users(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(100), nullable=False)

    def __init__(self, username, email, password):
        self.username = username
        self.email = email
        self.password = password

@app.route("/")
def Index():
    if "user" in session:
        username = session["user"]
        return render_template("Index.html", username=username)
    else:
        return redirect(url_for("login"))
    
@app.route("/logup", methods=["POST", "GET"])
def logup():
    if "user" in session:
        return redirect(url_for("Index"))
    
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        user = Users.query.filter_by(email=email).first()
        if user:
            flash("This email already exists !!")
            return redirect(url_for("logup"))
        else:
            usr = Users(username, email, password)
            db.session.add(usr)
            db.session.commit()
            flash("Account created successfully!")
            return redirect(url_for("login"))

    return render_template("logup.html")

@app.route("/login", methods=["POST", "GET"])
def login():
    if "user" in session:
        return redirect(url_for("Index"))
    
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        user = Users.query.filter_by(email=email, password=password).first()
        if user:
            session["user"] = user.username
            return redirect(url_for("Index"))
        else:
            flash("Wrong email or password !!")
            return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/useredit", methods=["POST", "GET"])
def useredit():
    if "user" not in session:
        return redirect(url_for("login"))

    user = Users.query.filter_by(username=session["user"]).first()

    if request.method == "POST":
        new_username = request.form["username"]
        new_email = request.form["email"]
        new_password = request.form["password"]

        existing_user = Users.query.filter_by(email=new_email).first()
        if existing_user and existing_user.id != user.id:
            flash("This email is already taken!")
            return redirect(url_for("useredit"))
        else:
            # Update user information
            user.username = new_username
            user.email = new_email
            user.password = new_password

            db.session.commit()
            flash("Your profile has been updated!")
            session["user"] = new_username
            return redirect(url_for("Index"))

    return render_template("Edit.html", user=user)

@app.route("/logout")
def logout():
    if "user" in session:
        flash("You have been logged out!")
        session.pop("user", None)
    return redirect(url_for("login"))

subprocess_list = {}
results = {}

def run_subprocess(process_id, script):
    process = subprocess.Popen(['python', script])
    process.wait()
    subprocess_list[process_id] = 'complete'
    with open('Top_Comments.txt', 'r') as file:
        results[process_id] = file.read()

@app.route('/start_process', methods=['POST'])
def start_process():
    media = request.form.get('media')
    process_id = str(time.time())
    subprocess_list[process_id] = 'running'
    
    if media == "Instagram":
        script = 'selenium_scripts/Instagram&Analyze.py'
    elif media == "LinkedIn":
        script = 'selenium_scripts/Linkedin&Analyze.py'
    else:
        script = 'selenium_scripts/Mix&Analyze.py'

    threading.Thread(target=run_subprocess, args=(process_id, script)).start()
    return jsonify({'process_id': process_id})

@app.route('/check_status/<process_id>', methods=['GET'])
def check_status(process_id):
    status = subprocess_list.get(process_id, 'not_found')
    return jsonify({'status': status})

@app.route('/get_results/<process_id>', methods=['GET'])
def get_results(process_id):
    result = results.get(process_id, 'No results found')
    return jsonify({'result': result})

@app.route('/FormSelection', methods=["POST"])
def FormSelection():
    media = request.form.get('media')
    print(f"Selected Media: {media}")  # Debugging line to check the media type

    if media == "Instagram":
        account_url = request.form.get('InstagramAccountURL')
        email = request.form.get('instagramEmail')
        password = request.form.get('instagramPassword')
        post_num = request.form.get('postNum')

    elif media == "LinkedIn":
        account_url = request.form.get('linkedinAccountURL')
        email = request.form.get('linkedinEmail')
        password = request.form.get('linkedinPassword')
        post_num = request.form.get('postNum')

    elif media == "Mix":
        account_url = request.form.get('mixInstagramURL')
        email = request.form.get('mixInstagramEmail')
        password = request.form.get('mixInstagramPassword')
        linkedin_account_url = request.form.get('mixLinkedinURL')
        linkedin_email = request.form.get('mixLinkedinEmail')
        linkedin_password = request.form.get('mixLinkedinPassword')
        post_num = request.form.get('postNum')

    else:
        return jsonify({'status': 'Invalid media type'}), 400

    
    with open('UserDatas.txt', 'w') as file:
        if media == "Mix":
            file.write(f"{account_url}\n")
            file.write(f"{email}\n")
            file.write(f"{password}\n")
            file.write(f"{linkedin_account_url}\n")
            file.write(f"{linkedin_email}\n")
            file.write(f"{linkedin_password}\n")
        else:
            file.write(f"{account_url}\n")
            file.write(f"{email}\n")
            file.write(f"{password}\n")
        
        file.write(f"{post_num}\n")

    return jsonify({'status': 'Data written'})

@app.route("/Result")
def Result():
    if "user" in session:
        with open('Top_Comments.txt', 'r', encoding='UTF-8') as file:
            top_comments_content = file.read()
        return render_template("Result.html", top_comments=top_comments_content)
    else:
        return redirect(url_for("login"))

    
@app.route('/download-photo')
def download_photo():
    try:
        # Path to the photo you want to allow users to download
        photo_path = 'Sentiment_Analysis_Results.png'
        return send_file(photo_path, as_attachment=True, download_name='Sentiment_Analysis_Results.png')
    except Exception as e:
        return f"An error occurred: {e}"
    
@app.route('/download-comments')
def download_comments():
    try:
        # Path to the photo you want to allow users to download
        comments_path = 'new_TrainData.txt'
        return send_file(comments_path, as_attachment=True, download_name='Comments.txt')
    except Exception as e:
        return f"An error occurred: {e}"
    

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
