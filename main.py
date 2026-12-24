
import streamlit as st
import sqlite3

conn = sqlite3.connect("library.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    book_id TEXT PRIMARY KEY,
    book_name TEXT,
    author TEXT,
    category TEXT,
    quantity INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    student_name TEXT,
    department TEXT,
    year TEXT,
    email TEXT
)
""")

conn.commit()

st.title("📚 AI Smart Library Management")

menu = st.sidebar.selectbox(
    "Menu",
    ["Dashboard", "Add Books", "View Books",
     "Student Registration", "View Students"]
)

if menu == "Dashboard":
    st.header("Library Dashboard")

    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    col1, col2 = st.columns(2)
    col1.metric("Total Book Titles", total_books)
    col2.metric("Registered Students", total_students)

elif menu == "Add Books":
    st.header("📖 Add New Book")

    book_id = st.text_input("Book ID")
    book_name = st.text_input("Book Name")
    author = st.text_input("Author Name")

    category = st.selectbox(
        "Category",
        ["ECE", "Computer Science", "AI & ML", "Others"]
    )

    quantity = st.number_input(
        "Quantity", min_value=1, step=1
    )

    if st.button("Save Book"):
        if book_id and book_name and author:
            try:
                cursor.execute(
                    "INSERT INTO books VALUES (?, ?, ?, ?, ?)",
                    (book_id, book_name, author, category, quantity)
                )
                conn.commit()
                st.success("Book Saved Successfully!")
            except sqlite3.IntegrityError:
                st.error("Book ID already exists!")
        else:
            st.warning("Fill all details")

elif menu == "View Books":
    st.header("📚 All Library Books")

    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    if books:
        st.dataframe(
            books,
            use_container_width=True
        )
    else:
        st.info("No books available")

elif menu == "Student Registration":
    st.header("🎓 Student Registration")

    student_id = st.text_input("Student ID")
    student_name = st.text_input("Student Name")

    department = st.selectbox(
        "Department",
        ["ECE", "CSE", "EEE", "IT", "Other"]
    )

    year = st.selectbox(
        "Year",
        ["First Year", "Second Year",
         "Third Year", "Final Year"]
    )

    email = st.text_input("Email ID")

    if st.button("Register Student"):
        if student_id and student_name and email:
            try:
                cursor.execute(
                    "INSERT INTO students VALUES (?, ?, ?, ?, ?)",
                    (student_id, student_name,
                     department, year, email)
                )
                conn.commit()
                st.success("Student Registered Successfully!")
            except sqlite3.IntegrityError:
                st.error("Student ID already exists!")
        else:
            st.warning("Please fill all details")

elif menu == "View Students":
    st.header("👨‍🎓 Registered Students")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:
        st.dataframe(
            students,
            use_container_width=True
        )
    else:
        st.info("No students registered")
