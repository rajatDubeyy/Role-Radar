"""Built-in sample resume and offline demo jobs.

Everything here is FICTIONAL - made up so the app is fully usable with no upload and no internet.
Demo jobs are always labelled 'Sample data' in the UI and have no real links.
"""

SAMPLE_RESUME = """Aarav Mehta
aarav.sample@example.com | +91 98765 43210
linkedin.com/in/aarav-sample | github.com/aarav-sample

SUMMARY
Final-year computer science student passionate about data and machine learning, with hands-on project experience in Python, SQL and cloud deployment.

EDUCATION
B.Tech, Computer Science - Example Institute of Technology, 2021 - 2025

SKILLS
Python, SQL, pandas, NumPy, scikit-learn, machine learning, statistics, Streamlit, Flask, Git, GitHub, Docker, Linux, data visualization, Power BI, Excel, REST API, communication, problem solving

PROJECTS
Customer Churn Predictor - Built a logistic regression and random forest pipeline with scikit-learn that improved recall by 18% over the baseline; deployed a Streamlit dashboard used by 40+ classmates.
Job Scraper - Developed a Python web scraping tool with Beautiful Soup that collected 5,000+ listings and automated a daily report, saving 6 hours per week.
Sales Dashboard - Designed a Power BI dashboard on SQL data; reduced manual reporting time by 60%.

EXPERIENCE
Data Analyst Intern - Sample Analytics Pvt Ltd, Jun 2024 - Aug 2024
Automated weekly Excel reports with Python and pandas, cut turnaround from 2 days to 3 hours.
Collaborated with a team of 5 to deliver a SQL-based KPI dashboard.

CERTIFICATIONS
Machine Learning Specialization; SQL for Data Analysis
"""

# (title, company, location, remote, description)
_RAW = [
    ("Junior Data Analyst", "Brightwave Analytics", "Bengaluru, India", False,
     "Analyse business data using SQL, Excel and Power BI. Build dashboards, data visualization and weekly reports. Python and pandas are a plus. Strong communication skills."),
    ("Python Developer", "Nimbus Labs", "Remote", True,
     "Build REST API services with Python, Flask and FastAPI. Work with PostgreSQL, Docker and Git in an agile team. Write tests with pytest."),
    ("Machine Learning Engineer", "Neuron Forge", "Pune, India", False,
     "Train and deploy machine learning models with Python, scikit-learn, PyTorch and TensorFlow. Docker, AWS and CI/CD experience required."),
    ("Data Scientist", "Quantic Works", "Remote", True,
     "Use Python, pandas, NumPy, statistics and machine learning to solve business problems. SQL and data visualization required. Regression and classification experience."),
    ("Frontend Developer", "Pixelforge Studio", "Hyderabad, India", False,
     "Build responsive interfaces with React, JavaScript, TypeScript, HTML and CSS. Git and Figma collaboration. Tailwind a plus."),
    ("Backend Engineer (Java)", "Stackhaven", "Chennai, India", False,
     "Design microservices with Java, Spring Boot, SQL and REST API. Docker, Kubernetes and Jenkins CI/CD. Solid data structures and algorithms."),
    ("DevOps Engineer", "Cloudloom", "Remote", True,
     "Manage AWS infrastructure with Terraform, Docker, Kubernetes and Linux. CI/CD with Jenkins and GitHub Actions. Bash scripting."),
    ("QA Automation Engineer", "TestTrail", "Noida, India", False,
     "Automate tests using Selenium, Python and pytest. Postman for APIs, Jira for tracking, CI/CD pipelines. Agile and Scrum."),
    ("Business Intelligence Analyst", "Insightly Demo Co", "Mumbai, India", False,
     "Create Tableau and Power BI dashboards on SQL data. Excel, data analysis and stakeholder communication."),
    ("NLP Engineer", "Lexi Labs", "Remote", True,
     "Build NLP systems with Python, Hugging Face, PyTorch and LLM tooling. Experience with generative ai, LangChain and deep learning."),
    ("Full-Stack Developer", "Cobalt Apps", "Remote", True,
     "Ship features with React, Node.js, MongoDB and REST API. HTML, CSS, JavaScript and Git. Docker is a plus."),
    ("Data Engineer", "Pipeline Pioneers", "Gurugram, India", False,
     "Build ETL data pipelines with Python, SQL, Spark and Airflow on AWS. Docker and Git. Data structures and Linux."),
    ("Python Automation Intern", "Scriptly Demo", "Remote", True,
     "Automate workflows with Python, web scraping, Beautiful Soup, Selenium and Excel. Git and Linux basics. Great for students."),
    ("Computer Vision Engineer", "Visionary Demo Labs", "Bengaluru, India", False,
     "Develop computer vision models with Python, OpenCV, PyTorch and deep learning. Docker and Linux."),
    ("Software Engineer", "Orbit Systems", "Remote", True,
     "Write clean code in Python or Java, with data structures, algorithms, SQL, Git and REST API experience. Strong problem solving and teamwork."),
    ("Cloud Support Associate", "Skyline Demo", "Kolkata, India", False,
     "Support customers on AWS and Azure. Linux, Bash, Git and communication skills."),
    ("Streamlit / Data App Developer", "Appenstein Demo", "Remote", True,
     "Build internal data apps with Python, Streamlit, pandas and SQL. Data visualization and Git. Machine learning a plus."),
    ("Analytics Engineer", "Metricly Demo", "Remote", True,
     "Model data with SQL and Python, build dashboards in Power BI or Tableau. Statistics, Git and communication."),
]


def demo_jobs():
    return [
        {"title": t, "company": c, "location": l, "remote": r, "description": d, "url": "", "source": "Sample data (offline demo)"}
        for t, c, l, r, d in _RAW
    ]
