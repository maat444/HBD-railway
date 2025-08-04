from flask import Flask, render_template, send_from_directory, redirect, url_for
from datetime import datetime
import os
import markdown
import yaml

app = Flask(__name__)

def get_blog_posts():
    posts = []
    posts_dir = os.path.join(app.root_path, 'posts')
    
    for filename in os.listdir(posts_dir):
        if filename.endswith('.md'):
            with open(os.path.join(posts_dir, filename), 'r', encoding='utf-8') as file:
                # Separar el frontmatter y el contenido
                content = file.read().split('---\n')
                if len(content) > 2:
                    front_matter = yaml.safe_load(content[1])
                    post_content = markdown.markdown('\n'.join(content[2:]))
                    
                    posts.append({
                        'slug': filename[:-3],
                        'title': front_matter.get('title', 'Sin título'),
                        'date': front_matter.get('date', datetime.now()),
                        'content': post_content,
                        'summary': front_matter.get('summary', '')
                    })
    
    return sorted(posts, key=lambda x: x['date'], reverse=True)

@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, 'static'),
        'favicon.ico', 
        mimetype='image/vnd.microsoft.icon'
    )

@app.route('/')
def index():
    return redirect(url_for('blog'))

@app.route('/blog')
def blog():
    posts = get_blog_posts()
    return render_template('blog.html', posts=posts)

@app.route('/blog/<slug>')
def post(slug):
    posts_dir = os.path.join(app.root_path, 'posts')
    post_path = os.path.join(posts_dir, f'{slug}.md')
    
    if os.path.exists(post_path):
        with open(post_path, 'r', encoding='utf-8') as file:
            content = file.read().split('---\n')
            front_matter = yaml.safe_load(content[1])
            post_content = markdown.markdown('\n'.join(content[2:]))
            
            post = {
                'title': front_matter.get('title', 'Sin título'),
                'date': front_matter.get('date', datetime.now()),
                'content': post_content
            }
            return render_template('post.html', post=post)
    return 'Post no encontrado', 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
