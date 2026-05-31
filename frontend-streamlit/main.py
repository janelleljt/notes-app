import streamlit as st
import requests
import os

st.set_page_config(page_title="Notes App", layout="wide")

st.title("Notes App Manager")

API_URL = os.environ.get("BACKEND_URL", "http://localhost:5000")

# Sidebar for navigation
operation = st.sidebar.radio(
    "Select Operation",
    ["Create", "Retrieve", "Update", "Delete"]
)

# CREATE
if operation == "Create":
    st.header("Create Note")
    with st.form("create_form"):
        title = st.text_input("Title")
        content = st.text_area("Content")
        submitted = st.form_submit_button("Create Note")
        
        if submitted:
            response = requests.post(
                f"{API_URL}/notes",
                json={"title": title, "content": content}
            )
            if response.status_code == 201:
                st.success("Note created successfully!")
                st.json(response.json())
            else:
                st.error(f"Error: {response.status_code}")

# RETRIEVE
elif operation == "Retrieve":
    st.header("Retrieve Notes")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Get All Notes"):
            response = requests.get(f"{API_URL}/notes")
            if response.status_code == 200:
                st.json(response.json())
            else:
                st.error("Failed to retrieve notes")
    
    with col2:
        note_id = st.number_input("Note ID", min_value=1, step=1)
        if st.button("Get Note by ID"):
            response = requests.get(f"{API_URL}/notes/{note_id}")
            if response.status_code == 200:
                st.json(response.json())
            else:
                st.error("Note not found")

# UPDATE
elif operation == "Update":
    st.header("Update Note")
    with st.form("update_form"):
        note_id = st.number_input("Note ID", min_value=1, step=1)
        title = st.text_input("New Title")
        content = st.text_area("New Content")
        submitted = st.form_submit_button("Update Note")
        
        if submitted:
            response = requests.put(
                f"{API_URL}/notes/{note_id}",
                json={"title": title, "content": content}
            )
            if response.status_code == 200:
                st.success("Note updated successfully!")
                st.json(response.json())
            else:
                st.error(f"Error: {response.status_code}")

# DELETE
elif operation == "Delete":
    st.header("Delete Note")
    note_id = st.number_input("Note ID to Delete", min_value=1, step=1)
    if st.button("Delete Note", type="secondary"):
        response = requests.delete(f"{API_URL}/notes/{note_id}")
        if response.status_code == 204:
            st.success("Note deleted successfully!")
        else:
            st.error(f"Error: {response.status_code}")