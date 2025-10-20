from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.fields.numeric import FloatField
from wtforms.validators import DataRequired
import requests
import os
from dotenv import load_dotenv
import json
from requests.exceptions import RequestException

with open('movies.json','r',encoding='utf-8') as f:
    local_movies = json.load(f)

def is_api_available():
    try:
        r = requests.get( "https://api.themoviedb.org/3/movie/550",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN_MOVIE_DB')}"},
            timeout=3)
        return r.status_code == 200
    except RequestException:
        return False

USE_API = is_api_available()
print(f"USE TMDB API: {USE_API}")

load_dotenv()
MOVIE_DB_APP_KEY = os.getenv('MOVIE_DB_APP_KEY')
ACCESS_TOKEN_MOVIE_DB = os.getenv('ACCESS_TOKEN_MOVIE_DB')


headers = {
    "accept": "application/json",
    "Authorization": f"Bearer {ACCESS_TOKEN_MOVIE_DB}"
}

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("APP_SECRET_KEY")
Bootstrap(app)

# CREATE DB
class Base(DeclarativeBase):
    pass
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI')
db = SQLAlchemy(model_class=Base)
db.init_app(app)
# CREATE TABLE
class Movie(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True,nullable=False )
    year: Mapped[int] = mapped_column(Integer)
    description : Mapped[str] = mapped_column(String)
    rating: Mapped[float] = mapped_column(Float,nullable=True)
    ranking: Mapped[int]= mapped_column(Integer,nullable=True)
    review: Mapped[str] = mapped_column(String,nullable=True)
    img_url: Mapped[str] = mapped_column(String(2048))

class EditForm(FlaskForm):
    rating = FloatField(label='rate',validators=[DataRequired()])
    review = StringField(label='review', validators=[DataRequired()])
    submit = SubmitField('Submit')

class AddForm(FlaskForm):
    title = StringField(label= "Movie Title", validators=[DataRequired()])
    submit = SubmitField('Add Movie')

with app.app_context():
    db.create_all()



@app.route("/")
def home():
    raw_movies=db.session.execute(db.select(Movie).order_by(Movie.rating)).scalars().all()
    raw_movies = raw_movies[::-1]
    all_movies = []
    for movie in raw_movies:
        movie.ranking = raw_movies.index(movie)+1
        all_movies.append(movie)
    return render_template("index.html", movies=all_movies)


@app.route("/edit",methods=['GET','POST'])
def edit():
    movie_id = request.args.get('movie_id')
    edit_movie = db.get_or_404(Movie,movie_id)
    edit_form = EditForm()
    if edit_form.validate_on_submit():
        edit_movie.rating = edit_form.rating.data
        edit_movie.review = edit_form.review.data
        db.session.commit()
        return redirect(url_for("home"))
    return render_template("edit.html",form = edit_form)

@app.route("/delete")
def delete():
    movie_id = request.args.get("movie_id")
    movie = db.get_or_404(Movie, movie_id)
    db.session.delete(movie)
    db.session.commit()
    return redirect(url_for('home'))

@app.route("/add",methods=['POST','GET'])
def add():
    add_form = AddForm()
    if add_form.validate_on_submit():
        movie_title = add_form.title.data
        return redirect(url_for('select',movie_title=movie_title))
    return render_template('add.html', form = add_form)
@app.route('/select')
def select():
    movie_title = request.args.get('movie_title')
    movie_list = find_movie(movie_title)
    return render_template('select.html',movies =  movie_list )

@app.route('/selected')
def selected():
    movie_id = request.args.get("movie_id")
    detailed = detailed_movie(movie_id)
    new_movie = Movie(title=detailed['title'],year=int(detailed['year']),
                      description =detailed['description'],img_url = detailed['img_url'])
    db.session.add(new_movie)
    db.session.commit()
    return redirect(url_for('edit', movie_id=new_movie.id))

def find_movie(title):
    if USE_API:
        url = "https://api.themoviedb.org/3/search/movie"
        #?query=matrix&include_adult=false&language=en-US&page=1
        parameters ={'query':title, 'include_adult' :'false','language':'en-US','page':'1'}
        response = requests.get(url,params=parameters, headers=headers).json()
        movie_raw_list = response['results']
        movie_list=[{'id': movie['id'],
                     'title':movie['title'],
                     'release_date': movie['release_date']} for movie in movie_raw_list]
        return movie_list
    else:
        return [{'id':idx, 'title':movie['title'], 'release_date':movie.get('year','')}
                for idx,movie in enumerate(local_movies)]

def detailed_movie(movie_id):
    if USE_API:
        image_url = "https://image.tmdb.org/t/p/w600_and_h900_bestv2"
        response = requests.get(f"https://api.themoviedb.org/3/movie/{movie_id}?language=en-US",headers=headers).json()
        details = {'title': response.get('title'),
                   'img_url': f"{image_url}{response.get('poster_path')}",
                    'year':response.get('release_date').split('-')[0],
                    'description': response.get('overview')}
        return details
    else:
        movie = local_movies[int(movie_id)]
        return {
            'title': movie['title'],
            'img_url': movie['poster_url'],
            'year': movie.get('year', ''),
            'description': movie.get('description', '')
        }
if __name__ == '__main__':
    app.run(debug=True)
