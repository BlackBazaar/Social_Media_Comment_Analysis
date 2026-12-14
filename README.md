# Social Media Comment Analysis

A Flask web application combined with Selenium scrapers that collects comments from Instagram and LinkedIn posts and runs analysis scripts on them. Users sign in through the web interface, and the collected comments can be downloaded as a text file.

## Features

- Flask web app with user accounts (SQLite database through Flask-SQLAlchemy)
- Selenium scrapers for **Instagram** and **LinkedIn** comments
- Separate analysis scripts for Instagram, LinkedIn and a combined (mixed) mode
- Download of the collected comments as `Comments.txt`
- Sample Turkish training text in `selenium_scripts/Train.txt`

## Project structure

```text
app.py               Flask application (routes, user model, download endpoint)
templates/           HTML templates
static/              CSS, JavaScript and images
instance/            Local SQLite database
selenium_scripts/    Scrapers, analysis scripts and main entry points
  Instagram-scraper.py, Instagram&Analyze.py, InstagramMain.py
  Linkedin-scraper.py,  Linkedin&Analyze.py,  LinkedinMain.py
  Mix&Analyze.py,       MixMain.py
```

## Tech stack

- Python 3
- Flask and Flask-SQLAlchemy
- Selenium with ChromeDriver
- HTML, CSS and JavaScript

## Getting started

```bash
git clone https://github.com/BlackBazaar/Social_Media_Comment_Analysis.git
cd Social_Media_Comment_Analysis
pip install flask flask-sqlalchemy selenium
python app.py
```

The development server starts on http://127.0.0.1:5000. The scrapers need a ChromeDriver build that matches your installed Chrome version, and an account on the target platform.

## Disclaimer

This project is for educational purposes. Make sure your use of any scraping code complies with the terms of service of the platform and with applicable privacy laws.


---

**Author:** Umut Kuruluk · [Portfolio](https://www.umutkuruluk.com/en/projects) · [LinkedIn](https://www.linkedin.com/in/umut-kuruluk/)
