from flask import Flask, render_template, request, redirect
import os
from datetime import datetime

app = Flask(__name__)
FILE_NAME = "books.txt"

if not os.path.exists(FILE_NAME):
    open(FILE_NAME, "w").close()


@app.route("/")
def home():
    books = []
    total = 0
    issued_count = 0

    with open(FILE_NAME, "r") as file:
        for line in file:
            data = line.strip().split(",")
            books.append(data)
            total += 1
            if data[3] == "Issued":
                issued_count += 1

    return render_template("index.html",
                           books=books,
                           total=total,
                           issued_count=issued_count)


@app.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        book_id = request.form["book_id"]
        title = request.form["title"]
        author = request.form["author"]

        with open(FILE_NAME, "a") as file:
            file.write(f"{book_id},{title},{author},Available,-\n")

        return redirect("/")
    return render_template("add.html")


@app.route("/issue/<book_id>")
def issue_book(book_id):
    update_status(book_id, "Issued")
    return redirect("/")


@app.route("/return/<book_id>")
def return_book(book_id):
    update_status(book_id, "Available")
    return redirect("/")


@app.route("/delete/<book_id>")
def delete_book(book_id):
    books = []
    with open(FILE_NAME, "r") as file:
        for line in file:
            data = line.strip().split(",")
            if data[0] != book_id:
                books.append(line)

    with open(FILE_NAME, "w") as file:
        file.writelines(books)

    return redirect("/")


@app.route("/search", methods=["POST"])
def search():
    keyword = request.form["keyword"]
    books = []

    with open(FILE_NAME, "r") as file:
        for line in file:
            if keyword.lower() in line.lower():
                books.append(line.strip().split(","))

    return render_template("index.html",
                           books=books,
                           total=len(books),
                           issued_count=sum(1 for b in books if b[3] == "Issued"))


def update_status(book_id, status):
    books = []
    with open(FILE_NAME, "r") as file:
        for line in file:
            data = line.strip().split(",")
            if data[0] == book_id:
                data[3] = status
                if status == "Issued":
                    data[4] = datetime.now().strftime("%d-%m-%Y")
                else:
                    data[4] = "-"
            books.append(",".join(data) + "\n")

    with open(FILE_NAME, "w") as file:
        file.writelines(books)


if __name__ == "__main__":
    app.run(debug=True)