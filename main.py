
import streamlit as st

st.set_page_config(
    page_title="AI Smart Library",
    page_icon="📚"
)

st.title("📚 AI-Based Smart Library")
st.subheader("Book Management System")

menu = st.sidebar.selectbox(
    "Select Menu",
    ["Dashboard", "Add Books"]
)

if menu == "Dashboard":
    st.header("Library Dashboard")
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Books", 100)
    col2.metric("Issued Books", 25)
    col3.metric("Available Books", 75)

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

    if st.button("Add Book"):
        if book_id and book_name and author:
            st.success("Book Added Successfully!")
            st.write("Book ID:", book_id)
            st.write("Book Name:", book_name)
            st.write("Author:", author)
            st.write("Category:", category)
            st.write("Quantity:", quantity)
        else:
            st.error("Please fill all details")
