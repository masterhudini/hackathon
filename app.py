from flask import Flask

app = Flask(__name__)

@app.route('/hello')
def hello():
    return 'Hello, World!'

@app.route('/how-is-your-day')
def how_is_your_day():
    return 'How is your day'

def hello():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run(debug=True)