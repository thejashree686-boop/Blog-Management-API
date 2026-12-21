from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

# Connect to database
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create database table
def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS blogs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            author TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Get all blogs
@app.route('/blogs', methods=['GET'])
def get_blogs():
    conn = get_db()
    blogs = conn.execute("SELECT * FROM blogs").fetchall()
    conn.close()
    return jsonify([dict(blog) for blog in blogs])

# Add a new blog
@app.route('/blogs', methods=['POST'])
def add_blog():
    data = request.get_json()
    if not data or not all(data.get(k) for k in ('title', 'content', 'author')):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO blogs (title, content, author) VALUES (?, ?, ?)",
        (data['title'], data['content'], data['author'])
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Blog created successfully"}), 201

# Update an existing blog
@app.route('/blogs/<int:blog_id>', methods=['PUT'])
def update_blog(blog_id):
    data = request.get_json()

    if not data or not all(data.get(k) for k in ('title', 'content', 'author')):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db()
    result = conn.execute(
        "UPDATE blogs SET title=?, content=?, author=? WHERE id=?",
        (data['title'], data['content'], data['author'], blog_id)
    )
    conn.commit()
    conn.close()

    if result.rowcount == 0:
        return jsonify({"error": "Blog not found"}), 404

    return jsonify({"message": "Blog updated successfully"})
# Delete an existing blog
@app.route('/blogs/<int:blog_id>', methods=['DELETE'])
def delete_blog(blog_id):
    conn = get_db()

    result = conn.execute(
        "DELETE FROM blogs WHERE id=?",
        (blog_id,)
    )

    conn.commit()
    conn.close()

    if result.rowcount == 0:
        return jsonify({"error": "Blog not found"}), 404

    return jsonify({"message": "Blog deleted successfully"})


# Run application
if __name__ == '__main__':
    create_table()
    app.run(debug=True)

