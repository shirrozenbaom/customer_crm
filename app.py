from flask import Flask,render_template,request,redirect,url_for,jsonify
from flask_sqlalchemy import SQLAlchemy

app=Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///customers.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False

db=SQLAlchemy(app)

class Customer(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(20),nullable=False)
    email=db.Column(db.String(120),nullable=False)
    phone=db.Column(db.String(50))
    company=db.Column(db.String(50))
    notes=db.Column(db.Text)

    def __repr__(self):
        return f"<Customer {self.name}>"

# דף הבית - מפנה לרשימת הלקוחות
@app.route('/')
def index():
    return redirect(url_for('customers_list'))

# הצגת כל הלקוחות
@app.route('/customers')
def customers_list():
    # שליפת כל הלקוחות מה-DB
    customers = Customer.query.order_by(Customer.id.desc()).all()
    return render_template('customers_list.html', customers=customers)

# יצירת לקוח חדש
@app.route('/customers/new', methods=['GET', 'POST'])
def customer_create():
    if request.method == 'POST':
        # קבלת נתונים מהטופס
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        company = request.form.get('company', '').strip()
        notes = request.form.get('notes', '').strip()

        # יצירת אובייקט Customer חדש
        new_customer = Customer(
            name=name,
            email=email,
            phone=phone,
            company=company,
            notes=notes
        )

        # הוספה ל-DB ושמירה
        db.session.add(new_customer)
        db.session.commit()

        # חזרה לרשימת הלקוחות
        return redirect(url_for('customers_list'))
    # אם זה GET – מציגים את הטופס ריק
    return render_template('customer_form.html', customer=None)

# עריכת לקוח קיים
@app.route('/customers/<int:customer_id>/edit', methods=['GET', 'POST'])
def customer_edit(customer_id):
    # מציאת הלקוח או 404 אם לא קיים
    customer = Customer.query.get_or_404(customer_id)

    if request.method == 'POST':
        # עדכון שדות לפי הטופס
        customer.name = request.form.get('name', '').strip()
        customer.email = request.form.get('email', '').strip()
        customer.phone = request.form.get('phone', '').strip()
        customer.company = request.form.get('company', '').strip()
        customer.notes = request.form.get('notes', '').strip()

        db.session.commit()
        return redirect(url_for('customers_list'))

    # אם GET – מציגים טופס עם הנתונים הקיימים
    return render_template('customer_form.html', customer=customer)

# מחיקת לקוח
@app.route('/customers/<int:customer_id>/delete')
def customer_delete(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    return redirect(url_for('customers_list'))

# REST API שמחזיר JSON של כל הלקוחות
@app.route('/api/customers')
def api_customers():
    customers = Customer.query.all()

    data = []
    for c in customers:
        data.append({
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "company": c.company,
            "notes": c.notes,
        })

    return jsonify(data)


if __name__ == '__main__':
    # יצירת הטבלאות (אם לא קיימות) לפני הרצת האפליקציה
    with app.app_context():
        db.create_all()
    # הרצת השרת
    app.run(debug=True)
