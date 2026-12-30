# Smart Placement Management System

An intelligent, web-based placement management platform that connects students with relevant job opportunities based on their technical skills, academic qualifications, career interests, and preferred locations.

## About the Project

The Smart Placement Management System is a database-driven web application developed to simplify the student placement and job discovery process.

The platform analyzes student profiles and job requirements to identify suitable job opportunities. It helps students understand their skill compatibility, academic eligibility, and missing skills before applying.

The main objective is to make job recommendations more relevant, accessible, and personalized for students and job seekers.

## Key Features

### 1. Student Profile Management
- Student registration and login.
- Manage academic information.
- Update CGPA, department, and graduation year.
- Add and manage technical skills.
- Select preferred job roles.
- Choose multiple preferred job locations.
- Edit and maintain profile information.

### 2. Intelligent Job Matching
- Match student skills with job requirements.
- Identify relevant job roles.
- Calculate skill compatibility.
- Display matched and missing skills.
- Evaluate academic eligibility.
- Provide understandable job recommendation statuses.

### 3. Job Management
- Collect job opportunities from supported career platforms and ATS sources.
- Store and organize job information.
- Identify and avoid duplicate job records.
- Categorize jobs based on companies, roles, skills, and locations.
- Analyze job requirements.

### 4. Location-Based Recommendations
- Consider students' preferred job locations.
- Prioritize South Indian opportunities.
- Support opportunities across India.
- Include remote and international opportunities.
- Help students discover opportunities beyond their immediate location.

### 5. Student Dashboard
- View relevant job opportunities.
- Check skill compatibility.
- View academic eligibility.
- Identify missing technical skills.
- Search and explore job listings.
- Access organized job recommendations.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Database | Oracle Database Free |
| Database Connectivity | python-oracledb |
| Frontend | HTML, CSS, JavaScript |
| Database Management | Oracle SQL Developer |
| Code Editor | Visual Studio Code |
| Version Control | Git and GitHub |

## Database Design

The application uses a relational database structure to organize student information, job opportunities, technical skills, career interests, and applications.

Major database tables include:

- STUDENTS
- SKILLS
- STUDENT_SKILLS
- ROLES
- STUDENT_INTERESTED_ROLES
- COMPANIES
- JOBS
- JOB_SKILLS
- APPLICATIONS

## How the System Works

1. Students register and create their profiles.
2. Students provide academic details, technical skills, career interests, and preferred locations.
3. Job opportunities are collected from supported sources.
4. Job information and requirements are processed and maintained in the database.
5. The matching engine compares student profiles with job requirements.
6. Academic eligibility and skill compatibility are evaluated.
7. Relevant job opportunities are displayed on the student dashboard.
8. Students can identify their matching skills and missing requirements.

## Installation and Setup

### Prerequisites

- Python 3.13 or above
- Oracle Database Free
- Oracle SQL Developer
- Visual Studio Code
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/Gayathri0828/smart-placement-management-system
```

### Step 2: Navigate to the Project Directory

```bash
cd smart-placement-management-system
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure the Database

Set up the required database tables and configure the application for your local Oracle Database installation.

### Step 7: Run the Application

```bash
python app.py
```

Open the local application URL displayed in the terminal.

## Project Objectives

- Simplify the student placement process.
- Improve job discovery through skill-based matching.
- Help students identify missing technical skills.
- Provide academic eligibility insights.
- Support personalized, location-based job recommendations.
- Maintain structured student and job information.
- Make relevant career opportunities easier to discover.

## Future Enhancements

- AI-powered job recommendations.
- Automated resume parsing and skill extraction.
- Email notifications for relevant opportunities.
- Company and placement administrator dashboards.
- Advanced placement analytics and reports.
- Integration with additional job platforms.

## Project Information

**Project Name:** Smart Placement Management System

**Project Domain:** Web Development, Database Management and Intelligent Job Recommendation

**Project Type:** Major Academic Project

**Developed By:** Batchu Indu Gayathri

**Department:** Information Technology

## License

This project is developed for academic and educational purposes.
