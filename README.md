# Bella Vista Salon

## Project Description

Bella Vista Salon is a Flask-based salon appointment booking prototype developed for EGN 475 Software Prototyping.

The application allows clients to browse salon services, create accounts, log in, and book appointments online. Staff members can manage salon services, view appointments, and update appointment statuses.

**Live Website:** https://anjugharti.pythonanywhere.com

## Target Users

- **Clients:** People who want to browse salon services and book appointments.
- **Staff:** Salon employees who manage services and customer appointments.

## Features

### Client Features
- View the homepage and salon services.
- View individual service details.
- Register a client account.
- Log in and log out.
- Book salon appointments.
- View personal appointment history.
- Cancel appointments.

### Staff Features
- Staff login.
- View the staff calendar.
- View all appointments.
- Add, edit, and delete salon services.
- Confirm, complete, and cancel appointments.
- Restricted access to staff-only pages.

### Validation and Security
- Prevent duplicate appointment bookings.
- Reject appointments with dates in the past.
- Validate appointment information.
- Restrict staff pages from regular clients.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- Jinja2
- pytest
- GitHub
- PythonAnywhere

## How to Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/anjugharti-cmyk/EGN475-Software-Prototyping.git
   ```

2. Open the project folder:

   ```bash
   cd EGN475-Software-Prototyping
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate the virtual environment.

   Windows:

   ```bash
   .venv\Scripts\activate
   ```

   Mac/Linux:

   ```bash
   source .venv/bin/activate
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Initialize the database:

   ```bash
   flask --app app init-db
   ```

7. Start the application:

   ```bash
   flask --app app run --debug
   ```

8. Open this address in your browser:

   http://127.0.0.1:5000

## Testing

The application includes automated tests using pytest.

Run the tests with:

```bash
pytest
```

The deployed website was also manually tested for:

- Client registration and login.
- Appointment booking.
- Staff login and calendar access.
- Appointment confirmation and cancellation.
- Client restrictions on staff-only pages.
- Mobile website usability.
- Feedback from an outside tester.

## Deployment

The application is deployed using PythonAnywhere.

Live URL: https://anjugharti.pythonanywhere.com

## Demo Staff Account

- Username: `staff`
- Password: `Staff@12345`

Clients can create their own accounts using the Register page.

## Developer

Anju Gharti Magar

EGN 475 – Software Prototyping
