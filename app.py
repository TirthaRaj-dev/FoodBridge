
from flask import Flask, render_template, request

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    message = None

    if request.method == "POST":
        message = "Login functionality will be activated after database integration."

    return render_template("login.html", message=message)


@app.route("/register", methods=["GET", "POST"])
def register():

    allowed_roles = ["donor", "ngo", "admin"]
    role = request.args.get("role", "donor").lower()

    if role not in allowed_roles:
        role = "donor"

    message = None

    if request.method == "POST":
        message = "Registration functionality will be activated after database integration."
        role = request.form.get("role", "donor").lower()

        if role not in allowed_roles:
            role = "donor"

    return render_template(
        "register.html",
        role=role,
        message=message
    )


if __name__ == "__main__":
    app.run(debug=True)
