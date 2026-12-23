from flask import Flask, request, jsonify
import sqlite3
import os
import requests
from dotenv import load_dotenv
from flask_cors import CORS


load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
USDA_API_KEY = os.getenv("USDA_API_KEY")
USDA_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"


app = Flask(__name__)
CORS(app)


# creates the database and called user table
def init_db():
    conn = sqlite3.connect('fitness.db' , timeout=10)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    c.execute ('''
    
     CREATE TABLE IF NOT EXISTS foodLog (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food TEXT,
            calories INTEGER NOT NULL,
            mealType TEXT NOT NULL,
            user TEXT NOT NULL
    
    )
    
    ''')


    c.execute ('''
    
   create table if not exists profile (
   
   id integer primary key autoincrement ,
   username text not null,
   age integer not null ,
   weight real not null ,
   height text not null ,
   gender text not null ,
   activity_lvl text ,
   goal text ,
   daily_cal integer
   
   
   
   )
    
    
    
    ''')

    conn.commit()
    conn.close()


init_db() # runs when app starts.

# to test something for now
@app.route('/')
def home():
    return "update"



@app.route('/signup' , methods=['POST'])
def sign_ups():
    data = request.json # takes the data from 'frontend' json and comes to the backend
    # stroes the user and password
    username = data['username']
    password = data['password']

    conn = sqlite3.connect('fitness.db', timeout=10)
    c = conn.cursor()
    c.execute( ' INSERT INTO users (username , password) VALUES (? , ?)  ',
        (username , password))
    conn.commit()
    conn.close()

    return jsonify ( {'message' : 'user created!'})


@app.route('/login' , methods=['POST'])
def login():
    data = request.json
    getUsername = data['username']
    getPassword = data['password']

    conn = sqlite3.connect('fitness.db', timeout=10)
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username = ? AND password = ?', (getUsername , getPassword))
    user = c.fetchone()
    conn.close()

    if user is None:
        return jsonify ({"message": "Invalid username OR password"}), 401
    else:
        return jsonify({"message": "login was successful!", "username": getUsername })


# when users reload it does not disappear you food log
# save meals to the database
@app.route('/meals' , methods=['POST'])

def save_meals():
    data = request.json
    food = data['food']
    calories = data['calories']
    meal_type = data['mealType']
    user = data['user']

    conn = sqlite3.connect('fitness.db', timeout=10)
    c = conn.cursor()
    c.execute('INSERT INTO foodLog (food, calories, mealType, user) VALUES (?, ?, ?, ?)',
              (food, calories, meal_type, user))
    conn.commit()
    conn.close()

    return jsonify({ "message": "Meal saved!" })




@app.route('/meals' , methods = ['GET'])
def get_meals():
    user = request.args.get('user')
    conn = sqlite3.connect('fitness.db' , timeout=10)
    c = conn.cursor()
    c.execute('SELECT * FROM foodLog WHERE user = ?', (user,))

    meals = c.fetchall()
    conn.close()

    if meals is None:
        return jsonify({"message": "Sorry empty information"})

    else:

        return jsonify({"meals": meals})




@app.route('/profile' , methods=['POST'])
def profile():
    data = request.json
    print("received data:", data)
    username = data['username']
    age = data['age']
    weight = data['weight']
    height = data['height']
    gender = data['gender']
    activtyLvl = data['activity_lvl']
    goal = data['goal']
    dailyCal = data['daily_cal']


    conn = sqlite3.connect('fitness.db', timeout=10)
    c = conn.cursor()
    c.execute(


        'insert into profile(username , age , weight , height , gender , activity_lvl , goal , daily_cal) values(? , ? , ? , ? , ?  , ?  , ? , ?)',
        (username, age, weight, height, gender, activtyLvl, goal, dailyCal)

    )





    conn.commit()
    conn.close()


    return jsonify({ 'message': 'Profile saved!' })


@app.route('/chat', methods=['POST'])
def chat():
    data = request.json or {}
    ask = (data.get('ask') or '').strip()

    if not ask:
        return jsonify({"error": "Please type a question."}), 400

    if not GEMINI_API_KEY:
        return jsonify({"error": "Server is missing the Gemini API key."}), 500

    prompt = (
        "You are a fitness assistant. Only answer fitness, nutrition, "
        f"and health related questions. User asks: {ask}"
    )

    try:
        response = requests.post(
            GEMINI_URL,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY,  # key in a header, not the URL
            },
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        result = response.json()
    except (requests.RequestException, ValueError) as e:
        print("Gemini request failed:", e)
        return jsonify({"error": "Could not reach the AI service."}), 502

    if not response.ok or "candidates" not in result:
        print("Gemini error:", result)  # shows in your terminal, not to users
        return jsonify({"error": "Something went wrong, try again."}), 502

    reply = result["candidates"][0]["content"]["parts"][0]["text"]
    return jsonify({"reply": reply})



# Food search: React sends ?query=chicken, Flask calls USDA with the secret key,
# and only the list of foods goes back to the browser.
@app.route('/food-search', methods=['GET'])
def food_search():
    query = (request.args.get('query') or '').strip()

    if not query:
        return jsonify({"foods": []})

    if not USDA_API_KEY:
        return jsonify({"error": "Server is missing the USDA API key."}), 500

    try:
        response = requests.post(
            USDA_URL,
            headers={"X-Api-Key": USDA_API_KEY, "Content-Type": "application/json"},
            json={"query": query, "pageSize": 10},
            timeout=15,
        )
        result = response.json()
    except (requests.RequestException, ValueError) as e:
        print("USDA request failed:", e)
        return jsonify({"error": "Could not reach the food database."}), 502

    if not response.ok:
        print("USDA error:", response.status_code, result)  # tells you exactly why
        return jsonify({"error": "Food search failed, try again."}), 502

    return jsonify({"foods": result.get("foods", [])})


@app.route('/profile', methods=['GET'])
def get_profile():
    username = request.args.get('username')

    conn = sqlite3.connect('fitness.db', timeout=10)
    c = conn.cursor()
    c.execute('SELECT daily_cal FROM profile WHERE username = ? ORDER BY id DESC LIMIT 1', (username,))
    row = c.fetchone()
    conn.close()

    if row is None:
        return jsonify({"daily_cal": 0})

    return jsonify({"daily_cal": row[0]})






if __name__ == '__main__':
    app.run(debug=True)






