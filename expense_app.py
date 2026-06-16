from flask import Flask ,render_template,request,redirect,url_for,jsonify,session

app=Flask(__name__)

app.secret_key='secret-key'
expenses=[]

@app.route('/')
def show_form():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('add_expense.html')


# @app.route('/')
# def show_form():
#     # return render_template('add_expense.html')
#     return redirect(url_for('login'))

@app.route('/add', methods=['POST'])
def expense_added():
    if 'username' not in session:
        return redirect(url_for('login'))
    amount=request.form.get('amount')
    category=request.form.get('category')
    description=request.form.get('description')
    try: 
        amount=int(amount)
    except ValueError:
        return "Amount must be a number", 400

    if amount <= 0  :
        return "Invalid Amount",400
    valid_categories = ['food', 'transport', 'shopping', 'bills']
    if category not in valid_categories:
        return "Invalid category", 400
    expenses.append({'amount':amount,'category':category,'description':description})
    # return render_template('expense_added.html',amount=amount,category=category,description=description)
    return redirect(url_for('expense_view'))


@app.route('/expenses')
def expense_view():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('view_expenses.html',expenses=expenses)

@app.route('/search')
def search():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    # user visits /search?category=food
    category = request.args.get('category', '')
    
    if not category:
        return "No category specified", 400
    
    # filter expenses
    filtered = [e for e in expenses if e['category'] == category]
    
    return render_template('search_results.html', 
                           category=category,
                           filtered=filtered,
                           total=sum(e['amount'] for e in filtered))

@app.route('/search_by_amount')
def search_amount():

    if 'username' not in session:
        return redirect(url_for('login'))
    # user visits /search_by_amount?min=100&max=500
    min_amount = request.args.get('min', 0)
    max_amount = request.args.get('max', 10000)
    
    try:
        min_amount = int(min_amount)
        max_amount = int(max_amount)
    except ValueError:
        return "Min and max must be numbers", 400
    
    # filter
    filtered = [e for e in expenses 
                if min_amount <= e['amount'] <= max_amount]
    
    return render_template('search_results.html',
                           search_type=f"Amount {min_amount}-{max_amount}",
                           filtered=filtered,
                           total=sum(e['amount'] for e in filtered))


@app.route('/api/expenses')
def api_expenses():
    if 'username' not in session:
        return redirect(url_for('login'))
    return jsonify(expenses)

@app.route('/api/expenses/<category>')
def api_by_category(category):
    if 'username' not in session:
        return redirect(url_for('login'))
    filtered = [e for e in expenses if e['category'] == category]
    return jsonify(filtered)

@app.route('/login',methods=['GET','POST'])
def login():
    
    if  request.method == 'GET':
        return render_template('login.html')
    
    username = request.form.get('username')
    password = request.form.get('password')
    
    # hardcoded for now (later this checks against DB)
    if username == 'ravi' and password == 'password123':
        session['username'] = username
        return redirect(url_for('show_form'))
    else:
        return "Invalid credentials", 401

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Protect the expense routes — only logged-in users can access


if __name__=='__main__':
    app.run(debug=True)


