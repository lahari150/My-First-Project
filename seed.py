from app import app, db, User, Product
from werkzeug.security import generate_password_hash

with app.app_context():
    db.create_all()

    admin_email = "admin@example.com"
    if not User.query.filter_by(email=admin_email).first():
        admin = User(
            name="Project Administrator",
            email=admin_email,
            password_hash=generate_password_hash("Admin@12345"),
            role="admin"
        )
        db.session.add(admin)

    if Product.query.count() == 0:
        db.session.add_all([
            Product(name="Wireless Headphones", description="Comfortable wireless headphones for everyday use.", price=1499.00, stock=20),
            Product(name="Smart Watch", description="A simple smart watch for notifications and activity tracking.", price=2499.00, stock=15),
            Product(name="Laptop Backpack", description="A durable backpack with a padded laptop compartment.", price=999.00, stock=30)
        ])

    db.session.commit()
    print("Database tables and sample products are ready.")
    print("Admin login: admin@example.com")
    print("Temporary password: Admin@12345")
    print("Change the temporary password before using this outside a local demo.")
