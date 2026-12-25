
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date, timedelta
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(
    page_title="AI Smart Library",
    page_icon="📚",
    layout="wide"
)

conn = sqlite3.connect("library.db")
cursor = conn.cursor()

# DATABASE TABLES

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

cursor.execute("""
CREATE TABLE IF NOT EXISTS issues (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    book_id TEXT,
    issue_date TEXT,
    due_date TEXT,
    status TEXT DEFAULT 'Issued'
)
""")

conn.commit()

# ADMIN LOGIN

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("📚 AI Smart Library Management")
    st.header("🔐 Admin Login")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login = st.form_submit_button("Login")

    if login:
        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid Username or Password")

    st.stop()

st.title("📚 AI Smart Library Management")

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

# SIDEBAR MENU

menu = st.sidebar.selectbox("Menu", [
    "Dashboard",
    "Add Books",
    "View Books",
    "Search Books",
    "Student Registration",
    "View Students",
    "Issue Book", 
    "Return Book",
    "View Issue Records",
    "Due Date & Fine",
    "Fine Management Report",
    "Book Availability Analytics",
    "Student Dashboard",
    "AI Book Recommendation", 
    "PDF Library Report"
])

# 1. DASHBOARD

if menu == "Dashboard":
    st.header("📊 Library Dashboard")

    cursor.execute("SELECT COUNT(*) FROM books")
    total_titles = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(quantity) FROM books")
    total_books = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM issues WHERE status='Issued'")
    issued_books = cursor.fetchone()[0]

    c1, c2, c3 = st.columns(3)
    c1.metric("Book Titles", total_titles)
    c2.metric("Students", total_students)
    c3.metric("Books Issued", issued_books)

    st.metric("Total Book Copies", total_books)

# 2. ADD BOOKS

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

# 3. VIEW BOOKS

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

# 4. SEARCH BOOKS

elif menu == "Search Books":
    st.header("🔍 Search & Filter Books")

    search_text = st.text_input(
        "Search by Book Name or Author"
    )

    cursor.execute("SELECT DISTINCT category FROM books")
    categories = [
        r[0] for r in cursor.fetchall() if r[0]
    ]

    selected_category = st.selectbox(
        "Filter by Category",
        ["All Categories"] + categories
    )

    available_only = st.checkbox(
        "Show Available Books Only"
    )

    query = "SELECT * FROM books WHERE 1=1"
    params = []

    if search_text:
        query += " AND (book_name LIKE ? OR author LIKE ?)"
        params.extend([
            f"%{search_text}%",
            f"%{search_text}%"
        ])

    if selected_category != "All Categories":
        query += " AND category = ?"
        params.append(selected_category)

    if available_only:
        query += " AND quantity > 0"

    cursor.execute(query, params)
    results = cursor.fetchall()

    if results:
        st.success(f"{len(results)} book(s) found")
        st.dataframe(results, use_container_width=True)
    else:
        st.info("No matching books found")

# 5. STUDENT REGISTRATION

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
        ["First Year", "Second Year", "Third Year", "Final Year"]
    )

    email = st.text_input("Email ID")

    if st.button("Register Student"):
        if student_id and student_name and email:
            try:
                cursor.execute(
                    "INSERT INTO students VALUES (?, ?, ?, ?, ?)",
                    (
                        student_id,
                        student_name,
                        department,
                        year,
                        email
                    )
                )
                conn.commit()
                st.success("Student Registered Successfully!")
            except sqlite3.IntegrityError:
                st.error("Student ID already exists!")
        else:
            st.warning("Please fill all details")

# 6. VIEW STUDENTS

elif menu == "View Students":
    st.header("👨‍🎓 Registered Students")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:
        st.dataframe(students, use_container_width=True)
    else:
        st.info("No students registered")

# 7. ISSUE BOOK

elif menu == "Issue Book":
    st.header("📕 Issue Book")

    cursor.execute(
        "SELECT student_id, student_name FROM students"
    )
    students = cursor.fetchall()

    cursor.execute("""
        SELECT book_id, book_name, quantity
        FROM books WHERE quantity > 0
    """)
    books = cursor.fetchall()

    if not students:
        st.warning("Please register a student first.")

    elif not books:
        st.warning("No books are currently available.")

    else:
        student = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x[0]} - {x[1]}"
        )

        book = st.selectbox(
            "Select Book",
            books,
            format_func=lambda x:
            f"{x[0]} - {x[1]} (Available: {x[2]})"
        )

        due_date = st.date_input(
            "Expected Return Date",
            value=date.today() + timedelta(days=14),
            min_value=date.today()
        )

        if st.button("Confirm Issue"):
            cursor.execute("""
                INSERT INTO issues
                (student_id, book_id, issue_date, due_date, status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                student[0],
                book[0],
                date.today().isoformat(),
                due_date.isoformat(),
                "Issued"
            ))

            cursor.execute(
                "UPDATE books SET quantity=quantity-1 WHERE book_id=?",
                (book[0],)
            )

            conn.commit()
            st.success("Book Issued Successfully!")

# 8. RETURN BOOK

elif menu == "Return Book":
    st.header("📗 Return Book")

    cursor.execute("""
        SELECT issues.issue_id, students.student_name,
               books.book_name, issues.due_date
        FROM issues
        JOIN students ON issues.student_id=students.student_id
        JOIN books ON issues.book_id=books.book_id
        WHERE issues.status='Issued'
    """)

    active_issues = cursor.fetchall()

    if active_issues:
        selected_issue = st.selectbox(
            "Select Book to Return",
            active_issues,
            format_func=lambda x:
            f"Issue {x[0]} - {x[1]} - {x[2]} (Due: {x[3]})"
        )

        if st.button("Confirm Return"):
            cursor.execute(
                "UPDATE issues SET status='Returned' WHERE issue_id=?",
                (selected_issue[0],)
            )

            cursor.execute("""
                UPDATE books SET quantity=quantity+1
                WHERE book_id=(
                    SELECT book_id FROM issues WHERE issue_id=?
                )
            """, (selected_issue[0],))

            conn.commit()
            st.success("Book Returned Successfully!")
    else:
        st.info("No books are currently issued.")

# 9. VIEW ISSUE RECORDS

elif menu == "View Issue Records":
    st.header("📋 Book Issue Records")

    cursor.execute("""
        SELECT issues.issue_id, students.student_name,
               books.book_name, issues.issue_date,
               issues.due_date, issues.status
        FROM issues
        JOIN students ON issues.student_id=students.student_id
        JOIN books ON issues.book_id=books.book_id
        ORDER BY issues.issue_id DESC
    """)

    records = cursor.fetchall()

    if records:
        st.dataframe(records, use_container_width=True)
    else:
        st.info("No issue records available")

# 10. DUE DATE AND FINE

elif menu == "Due Date & Fine":
    st.header("📅 Due Date & Fine Management")
    st.write("Fine Rate: ₹5 per late day")

    cursor.execute("""
        SELECT issues.issue_id, students.student_name,
               books.book_name, issues.issue_date,
               issues.due_date
        FROM issues
        JOIN students ON issues.student_id=students.student_id
        JOIN books ON issues.book_id=books.book_id
        WHERE issues.status='Issued'
    """)

    active_issues = cursor.fetchall()

    total_fine = 0
    overdue_count = 0

    if active_issues:
        for issue in active_issues:
            due = date.fromisoformat(issue[4])
            late_days = max(0, (date.today() - due).days)
            fine = late_days * 5

            total_fine += fine

            if late_days > 0:
                overdue_count += 1

            st.subheader(f"📘 {issue[2]}")
            st.write(f"Student: {issue[1]}")
            st.write(f"Issue Date: {issue[3]}")
            st.write(f"Due Date: {issue[4]}")
            st.write(f"Late Days: {late_days}")
            st.write(f"Pending Fine: ₹{fine}")

            if late_days > 0:
                st.warning("Book is overdue!")
            else:
                st.success("Within due date")

            st.divider()

        c1, c2 = st.columns(2)
        c1.metric("Overdue Books", overdue_count)
        c2.metric("Total Pending Fine", f"₹{total_fine}")

    else:
        st.info("No active issued books.")

# 11. FINE MANAGEMENT REPORT

elif menu == "Fine Management Report":
    st.header("📊 Fine Management Report")
    st.write("Fine Rate: ₹5 per late day")

    cursor.execute("""
        SELECT students.student_id,
               students.student_name,
               books.book_name,
               issues.due_date
        FROM issues
        JOIN students ON issues.student_id=students.student_id
        JOIN books ON issues.book_id=books.book_id
        WHERE issues.status='Issued'
    """)

    records = cursor.fetchall()

    total_fine = 0
    overdue_count = 0
    report = []

    for record in records:
        due = date.fromisoformat(record[3])
        late_days = max(0, (date.today() - due).days)
        fine = late_days * 5
        total_fine += fine

        if late_days > 0:
            overdue_count += 1
            report.append({
                "Student ID": record[0],
                "Student Name": record[1],
                "Book Name": record[2],
                "Due Date": record[3],
                "Late Days": late_days,
                "Fine Amount": f"₹{fine}"
            })

    col1, col2 = st.columns(2)
    col1.metric("Overdue Books", overdue_count)
    col2.metric("Total Pending Fine", f"₹{total_fine}")

    st.subheader("Overdue Student Details")

    if report:
        st.dataframe(report, use_container_width=True)
    else:
        st.success("No overdue books!")

# 12. BOOK AVAILABILITY ANALYTICS

elif menu == "Book Availability Analytics":
    st.header("📊 Book Availability Analytics")

    cursor.execute("SELECT SUM(quantity) FROM books")
    total_books = cursor.fetchone()[0] or 0

    cursor.execute("""
        SELECT COUNT(*) FROM issues
        WHERE status='Issued'
    """)
    issued_books = cursor.fetchone()[0]

    available_books = max(0, total_books - issued_books)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Books", total_books)
    col2.metric("Available Books", available_books)
    col3.metric("Issued Books", issued_books)

    st.subheader("📚 Category-wise Book Count")

    cursor.execute("""
        SELECT category, SUM(quantity)
        FROM books
        GROUP BY category
    """)

    category_data = cursor.fetchall()

    if category_data:
        df = pd.DataFrame(
            category_data,
            columns=["Category", "Book Count"]
        )
        st.bar_chart(df.set_index("Category"))
    else:
        st.info("No book data available.")

# 13. STUDENT DASHBOARD

elif menu == "Student Dashboard":
    st.header("🎓 Student Dashboard")

    cursor.execute("""
        SELECT student_id, student_name
        FROM students ORDER BY student_name
    """)
    students = cursor.fetchall()

    if students:
        selected_student = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x[0]} - {x[1]}"
        )

        cursor.execute("""
            SELECT books.book_name,
                   issues.issue_date,
                   issues.due_date
            FROM issues
            JOIN books ON issues.book_id=books.book_id
            WHERE issues.student_id=?
            AND issues.status='Issued'
        """, (selected_student[0],))

        student_issues = cursor.fetchall()

        total_issued = len(student_issues)
        overdue_count = 0
        total_fine = 0
        rows = []

        for item in student_issues:
            due = date.fromisoformat(item[2])
            late_days = max(0, (date.today() - due).days)
            fine = late_days * 5
            total_fine += fine

            if late_days > 0:
                overdue_count += 1

            rows.append({
                "Book Name": item[0],
                "Issue Date": item[1],
                "Due Date": item[2],
                "Late Days": late_days,
                "Pending Fine": f"₹{fine}"
            })

        st.subheader(f"Student: {selected_student[1]}")

        c1, c2, c3 = st.columns(3)
        c1.metric("Issued Books", total_issued)
        c2.metric("Overdue Books", overdue_count)
        c3.metric("Pending Fine", f"₹{total_fine}")

        if rows:
            st.subheader("Book Details")
            st.dataframe(rows, use_container_width=True)
        else:
            st.info("This student has no active issued books.")

    else:
        st.info("No students registered.")
        
        elif menu == "PDF Library Report":

    st.header("📄 PDF Library Report")

    from reportlab.pdfgen import canvas
    from io import BytesIO

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)

    # Report Title
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(150, 800, "AI SMART LIBRARY REPORT")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 760, f"Report Date: {date.today()}")

    # Book Details
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 720, "BOOK DETAILS")

    pdf.setFont("Helvetica", 10)
    y = 690

    for book in books:
        pdf.drawString(
            50, y,
            f"{book[0]} - {book[1]} - {book[2]} - Qty: {book[4]}"
        )
        y -= 20

        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = 800

    # Student Details
    pdf.showPage()
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 800, "STUDENT DETAILS")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    pdf.setFont("Helvetica", 10)
    y = 770

    for student in students:
        pdf.drawString(
            50, y,
            f"{student[0]} - {student[1]} - {student[2]}"
        )
        y -= 20

        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = 800

    # Generate PDF
    pdf.save()
    buffer.seek(0)

    st.success("PDF Report Generated Successfully!")

    st.download_button(
        label="📥 Download PDF Report",
        data=buffer,
        file_name="Library_Report.pdf",
        mime="application/pdf"
    )

# 14. AI BOOK RECOMMENDATION

elif menu == "AI Book Recommendation":
    st.header("🤖 AI Book Recommendation System")

    cursor.execute("""
        SELECT book_id, book_name, author, category
        FROM books
    """)
    books = cursor.fetchall()

    if len(books) < 2:
        st.warning(
            "Please add at least two books to get recommendations."
        )
    else:
        book_names = [
            f"{b[1]} - {b[0]}" for b in books
        ]

        selected_name = st.selectbox(
            "Choose a Book",
            book_names
        )

        if st.button("Get AI Recommendations"):
            selected_index = book_names.index(selected_name)

            descriptions = [
                f"{b[1]} {b[2]} {b[3]}" for b in books
            ]

            vectorizer = TfidfVectorizer()
            matrix = vectorizer.fit_transform(descriptions)
            similarity = cosine_similarity(matrix)

            scores = list(
                enumerate(similarity[selected_index])
            )
            scores.sort(
                key=lambda x: x[1],
                reverse=True
            )

            st.subheader("Recommended Books")
            count = 0

            for index, score in scores:
                if index != selected_index and score > 0:
                    st.write(f"📘 **{books[index][1]}**")
                    st.write(f"Author: {books[index][2]}")
                    st.write(f"Category: {books[index][3]}")
                    st.write(
                        f"Similarity: {score * 100:.2f}%"
                    )
                    st.divider()
                    count += 1

            if count == 0:
                st.info("No similar books found").
                        
    elif menu == "PDF Library Report":
                st.header("📄 PDF Library Report")

                from reportlab.pdfgen import canvas
                from io import BytesIO

                 buffer = BytesIO()
                 pdf = canvas.Canvas(buffer)

                 pdf.setFont("Helvetica-Bold", 18)
                 pdf.drawString(150, 800, "AI SMART LIBRARY REPORT")

                 pdf.setFont("Helvetica", 12)
                 pdf.drawString(50, 750, f"Report Date: {date.today()}")

                 pdf.drawString(50, 710, "Library Management System")
                 pdf.drawString(50, 680, "Report generated successfully.")

                 pdf.save()
                 buffer.seek(0)

                 st.download_button(
                     label="📥 Download PDF Report",
                     data=buffer,
                     file_name="Library_Report.pdf",
                     mime="application/pdf"
               )
    
    conn.close()
