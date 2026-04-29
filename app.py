from flask import Flask, render_template_string, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'jobportal_secret_key'

# Sample job data
jobs = [
    {"id": 1, "title": "Python Developer", "company": "TechCorp", "location": "Remote", "description": "Looking for a Python developer with Flask experience. Must be proficient in Python, Flask, and REST APIs.", "requirements": "• 2+ years Python experience\n• Flask or Django knowledge\n• REST API development\n• Database design skills"},
    {"id": 2, "title": "Web Developer", "company": "WebSolutions", "location": "New York, NY", "description": "Full-stack web developer needed. Work on modern web applications using React and Node.js.", "requirements": "• HTML, CSS, JavaScript\n• React or Vue.js\n• Node.js backend\n• Git version control"},
    {"id": 3, "title": "Data Analyst", "company": "DataInsights", "location": "San Francisco, CA", "description": "Analyze data and create reports. Help businesses make data-driven decisions.", "requirements": "• SQL expertise\n• Python/R for data analysis\n• Tableau or Power BI\n• Statistical analysis"},
    {"id": 4, "title": "Software Engineer", "company": "InnovateTech", "location": "Austin, TX", "description": "Build scalable applications. Work on cloud-native solutions and microservices.", "requirements": "• Object-oriented programming\n• Cloud platforms (AWS/Azure)\n• Microservices architecture\n• Agile methodology"},
]

# Store applications in memory
applications = []

# HTML Template for index page
INDEX_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Job Portal - Find Your Dream Job</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; }
        header { text-align: center; color: white; margin-bottom: 40px; }
        header h1 { font-size: 42px; margin-bottom: 10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.2); }
        header p { font-size: 18px; opacity: 0.9; }
        .job-list { display: flex; flex-direction: column; gap: 20px; }
        .job-card { background: white; border-radius: 12px; padding: 25px; box-shadow: 0 10px 30px rgba(0,0,0,0.15); transition: transform 0.3s, box-shadow 0.3s; }
        .job-card:hover { transform: translateY(-5px); box-shadow: 0 15px 40px rgba(0,0,0,0.2); }
        .job-title { font-size: 22px; color: #2c3e50; margin-bottom: 8px; cursor: pointer; text-decoration: none; display: block; }
        .job-title:hover { color: #667eea; }
        .job-company { color: #667eea; font-weight: 600; font-size: 16px; margin-bottom: 5px; }
        .job-location { color: #7f8c8d; font-size: 14px; margin-bottom: 15px; display: flex; align-items: center; gap: 5px; }
        .job-description { color: #555; line-height: 1.6; margin-bottom: 15px; }
        .apply-btn { display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 30px; border-radius: 25px; text-decoration: none; font-weight: 600; transition: transform 0.2s; }
        .apply-btn:hover { transform: scale(1.05); }
        .flash-messages { margin-bottom: 20px; }
        .flash { padding: 15px; border-radius: 8px; margin-bottom: 10px; }
        .flash.success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚀 Job Portal</h1>
            <p>Find your dream job and apply directly</p>
        </header>
        
        {% with messages = get_flashed_messages() %}
        {% if messages %}
        <div class="flash-messages">
            {% for message in messages %}
            <div class="flash success">{{ message }}</div>
            {% endfor %}
        </div>
        {% endif %}
        {% endwith %}
        
        <div class="job-list">
            {% for job in jobs %}
            <div class="job-card">
                <a href="{{ url_for('job_apply', job_id=job.id) }}" class="job-title">{{ job.title }}</a>
                <div class="job-company">{{ job.company }}</div>
                <div class="job-location">📍 {{ job.location }}</div>
                <p class="job-description">{{ job.description }}</p>
                <a href="{{ url_for('job_apply', job_id=job.id) }}" class="apply-btn">Apply Now</a>
            </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>
"""

# HTML Template for apply form
APPLY_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Apply for {{ job.title }} - Job Portal</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 700px; margin: 0 auto; }
        .back-link { color: white; text-decoration: none; display: inline-flex; align-items: center; gap: 5px; margin-bottom: 20px; }
        .back-link:hover { text-decoration: underline; }
        .form-card { background: white; border-radius: 12px; padding: 35px; box-shadow: 0 10px 30px rgba(0,0,0,0.15); }
        .job-info { background: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 30px; }
        .job-info h2 { color: #2c3e50; margin-bottom: 10px; }
        .job-info .company { color: #667eea; font-weight: 600; }
        .job-info .location { color: #7f8c8d; font-size: 14px; margin-top: 5px; }
        .job-info .requirements { margin-top: 15px; padding-top: 15px; border-top: 1px solid #dee2e6; white-space: pre-line; }
        h1 { color: #2c3e50; margin-bottom: 30px; text-align: center; }
        .form-group { margin-bottom: 20px; }
        .form-group label { display: block; color: #2c3e50; font-weight: 600; margin-bottom: 8px; }
        .form-group input, .form-group textarea, .form-group select { width: 100%; padding: 12px; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 16px; transition: border-color 0.3s; }
        .form-group input:focus, .form-group textarea:focus, .form-group select:focus { outline: none; border-color: #667eea; }
        .form-group textarea { min-height: 100px; resize: vertical; }
        .submit-btn { width: 100%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px; border: none; border-radius: 8px; font-size: 18px; font-weight: 600; cursor: pointer; transition: transform 0.2s; }
        .submit-btn:hover { transform: scale(1.02); }
    </style>
</head>
<body>
    <div class="container">
        <a href="{{ url_for('index') }}" class="back-link">← Back to Jobs</a>
        
        <div class="form-card">
            <div class="job-info">
                <h2>{{ job.title }}</h2>
                <div class="company">{{ job.company }}</div>
                <div class="location">📍 {{ job.location }}</div>
                <div class="requirements"><strong>Requirements:</strong><br>{{ job.requirements }}</div>
            </div>
            
            <h1>Job Application Form</h1>
            
            <form method="POST" action="{{ url_for('submit_application', job_id=job.id) }}">
                <div class="form-group">
                    <label for="full_name">Full Name *</label>
                    <input type="text" id="full_name" name="full_name" required placeholder="Enter your full name">
                </div>
                
                <div class="form-group">
                    <label for="email">Email Address *</label>
                    <input type="email" id="email" name="email" required placeholder="Enter your email">
                </div>
                
                <div class="form-group">
                    <label for="phone">Phone Number *</label>
                    <input type="tel" id="phone" name="phone" required placeholder="Enter your phone number">
                </div>
                
                <div class="form-group">
                    <label for="experience">Years of Experience *</label>
                    <select id="experience" name="experience" required>
                        <option value="">Select experience</option>
                        <option value="0-1">0-1 years</option>
                        <option value="1-2">1-2 years</option>
                        <option value="2-3">2-3 years</option>
                        <option value="3-5">3-5 years</option>
                        <option value="5+">5+ years</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="skills">Skills & Technologies</label>
                    <textarea id="skills" name="skills" placeholder="List your relevant skills (e.g., Python, Flask, SQL, etc.)"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="cover_letter">Cover Letter / Message</label>
                    <textarea id="cover_letter" name="cover_letter" placeholder="Tell us why you're a great fit for this role..."></textarea>
                </div>
                
                <button type="submit" class="submit-btn">Submit Application</button>
            </form>
        </div>
    </div>
</body>
</html>
"""

# HTML Template for success page
SUCCESS_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Application Submitted - Job Portal</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; display: flex; align-items: center; justify-content: center; }
        .container { max-width: 500px; text-align: center; }
        .success-card { background: white; border-radius: 12px; padding: 40px; box-shadow: 0 10px 30px rgba(0,0,0,0.15); }
        .success-icon { font-size: 60px; margin-bottom: 20px; }
        h1 { color: #2c3e50; margin-bottom: 15px; }
        .job-title { color: #667eea; font-size: 18px; margin-bottom: 25px; }
        p { color: #7f8c8d; line-height: 1.6; margin-bottom: 30px; }
        .home-btn { display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 30px; border-radius: 25px; text-decoration: none; font-weight: 600; }
    </style>
</head>
<body>
    <div class="container">
        <div class="success-card">
            <div class="success-icon">✅</div>
            <h1>Application Submitted!</h1>
            <div class="job-title">{{ job.title }} at {{ job.company }}</div>
            <p>Thank you for applying! We have received your application and will review it shortly. We will contact you if your qualifications match our requirements.</p>
            <a href="{{ url_for('index') }}" class="home-btn">Browse More Jobs</a>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(INDEX_HTML, jobs=jobs)

@app.route('/apply/<int:job_id>')
def job_apply(job_id):
    job = next((j for j in jobs if j['id'] == job_id), None)
    if not job:
        flash('Job not found')
        return redirect(url_for('index'))
    return render_template_string(APPLY_HTML, job=job)

@app.route('/submit/<int:job_id>', methods=['POST'])
def submit_application(job_id):
    job = next((j for j in jobs if j['id'] == job_id), None)
    if not job:
        flash('Job not found')
        return redirect(url_for('index'))
    
    # Collect form data
    application = {
        'job_id': job_id,
        'job_title': job['title'],
        'company': job['company'],
        'full_name': request.form.get('full_name'),
        'email': request.form.get('email'),
        'phone': request.form.get('phone'),
        'experience': request.form.get('experience'),
        'skills': request.form.get('skills'),
        'cover_letter': request.form.get('cover_letter')
    }
    
    # Store application (in production, save to database)
    applications.append(application)
    
    # Show success page
    return render_template_string(SUCCESS_HTML, job=job)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)