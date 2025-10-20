# Favorite Movies Web App

This project is a Flask web application that displays your top 10 favorite movies and allows you to add, edit, and delete movies.  

---

## Features

- Display movies with ranking based on rating
- Add new movies
- Edit movie rating and review
- Delete movies
- Built with **Bootstrap 5**
- Uses **SQLite** for storing data
- **Fallback to local JSON** if internet or TMDB API is unavailable

---

## How It Works

1. If **internet and TMDB API** are available, movie data is fetched from the API.
2. If the API is not reachable, the app uses local data (`movies.json`).
3. All movie operations work offline using local data.

---

## Installation & Running

1. Clone the repository:

```bash
git clone https://github.com/username/python-bootcamp.git
cd python-bootcamp
```
2.Create a virtual environment and install dependencies
```
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```
3.Create a .env file (optional, for using TMDB API)
```
ACCESS_TOKEN_MOVIE_DB=your_tmdb_access_token
APP_SECRET_KEY=any_random_secret_key
DATABASE_URI=sqlite:///movies.db
```
4.Run the app
```
python main.py
```
5.Open your browser and go to
```
http://127.0.0.1:5000/
```

---


## Important Notes

- The SQLite database is not included in the repo; it will be created automatically on first run.  
- If internet and VPN are available, the app uses TMDB API for searching movies.  
- If the API is unreachable, the app uses movies.json as local data.  
- To add new movies offline, you can either use the app forms or manually add entries to movies.json.  
