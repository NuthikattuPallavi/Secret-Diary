import os
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime

# Google Drive Imports
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

app = Flask(__name__)

USER_FILE = 'users.txt'
SCOPES = ['https://www.googleapis.com/auth/drive.file']



def authenticate_drive():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('drive', 'v3', credentials=creds)

def upload_diary_entry_to_drive(filename, content):
   
    service = authenticate_drive()


    with open(filename, 'w') as f:
        f.write(content)

    file_metadata = {'name': filename}
    media = MediaFileUpload(filename, mimetype='text/plain')
    uploaded_file = service.files().create(
        body=file_metadata,
        media_body=media,
        fields='id'
    ).execute()

    os.remove(filename)
    print(f"Uploaded to Drive with file ID: {uploaded_file.get('id')}")


@app.route('/')
def frontpage():
    return render_template('frontpage.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/signupsuccess', methods=['POST'])
def signupsuccess():
    username = request.form['username']
    password = request.form['password']
    confirm_password = request.form['confirmPassword']

    if password != confirm_password:
        return "Passwords do not match. Please go back and try again."

    with open(USER_FILE, 'a') as f:
        f.write(f"{username},{password}\n")

    return redirect(url_for('theme1'))

@app.route('/view_accounts')
def view_accounts():
    accounts = []
    try:
        with open(USER_FILE, 'r') as f:
            accounts = f.readlines()
    except FileNotFoundError:
        return "No accounts found."
    return render_template('view_accounts.html', accounts=accounts)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        try:
            with open(USER_FILE, 'r') as f:
                users = f.readlines()
                for user in users:
                    parts = user.strip().split(',')
                    if len(parts) != 2:
                        continue  # skip malformed lines
                    saved_username, saved_password = parts
                    if username == saved_username and password == saved_password:
                        print(f"Login successful for: {username}")
                        return render_template('theme1.html')

        except FileNotFoundError:
            return render_template('login.html', error="User file not found.")

        # If login fails
        return render_template('login.html', error="Invalid username or password.")

    return render_template('login.html')  # GET request

@app.route('/theme1')
def theme1():
    return render_template('theme1.html')

@app.route('/year<theme>', methods=['GET', 'POST'])
def year(theme):
    return render_template(f'year{theme}.html')

@app.route('/month<theme>', methods=['GET', 'POST'])
def month(theme):
    return render_template(f'month{theme}')

@app.route('/day<theme>', methods=['GET', 'POST'])
def day(theme):
    return render_template(f'day{theme}')

@app.route('/submit_entry', methods=['POST'])
def submit_entry():
    entry_text = request.form['entry']
    now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f'diary_{now}.txt'
    upload_diary_entry_to_drive(filename, entry_text)
    return "Diary entry saved to Google Drive!"

@app.route('/diary')
def diary():
    os.system('java DiaryPage')
    return ""

if __name__ == '__main__':
    app.run(debug=True)
