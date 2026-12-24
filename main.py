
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
conn.commit()

st.title("📚 AI Smart Library Management")

menu = st.sidebar.selectbox(
    "Menu",
    ["Dashboard", "Add Books", "View Books"]
)

if menu == "Dashboard":
    st.header("Library Dashboard")
    cursor.execute("SELECT COUNT(*) FROM books")
    total = cursor.fetchone()[0]
    st.metric("Total Book Titles", total)

elif menu == "Add Books":
    st.header("Add New Book")

    book_id = st.text_input("Book ID")
    book_name = st.text_input("Book Name")
    author = st.text_input("Author")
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
    st.header("All Library Books")
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    if books:
        st.dataframe(
            books,
            column_config=None,
            use_container_width=True
        )
    else:
        st.info("No books available")
