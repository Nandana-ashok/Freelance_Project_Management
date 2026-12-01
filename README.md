# Freelance Project Management System

A backend application built using **Python, Django, and Django REST Framework** to manage freelance projects through a structured workflow involving clients, staff, project managers, and team members.

## Key Features

- **JWT Authentication:** Secure user authentication and protected API endpoints.
- **User Management:** User registration and management.
- **Project Requests:** Clients can submit project requests with requirements, budgets, expected timelines, and technology preferences.
- **Request Approval:** Staff can review, accept, or reject client requests.
- **Project Management:** Accepted requests are converted into projects, which project managers can manage and update.
- **Team Management:** Project managers can add and remove registered users as project members.
- **Task Management:** Create tasks, assign them to project members, and manage task details.
- **Task Status Tracking:** Project managers and assigned members can update task statuses.
- **Role-Based Access Control:** Permissions determine what clients, staff, project managers, and members can access and modify.
- **Data Validation:** Serializer-level validation for project dates, task assignments, and membership rules.
- **Automated API Testing:** Django REST Framework API tests to verify important workflows and permission rules.

## Technology Stack

- Python
- Django
- Django REST Framework
- Django REST Framework Simple JWT
- SQLite / configured database
- VS Code HTTP Client for API testing

## Project Objective

To develop a structured backend system that simplifies freelance project workflows, from initial client requests and approval to project execution, team collaboration, and task tracking.
