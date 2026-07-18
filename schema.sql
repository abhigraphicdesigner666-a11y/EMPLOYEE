-- Schema DDL for JavaGoat HR (Supabase / PostgreSQL)

-- 1. Departments Table
CREATE TABLE IF NOT EXISTS departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    code VARCHAR(20) NOT NULL UNIQUE,
    manager_name VARCHAR(100),
    budget NUMERIC(12, 2) DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Positions Table
CREATE TABLE IF NOT EXISTS positions (
    id SERIAL PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    department_id INT REFERENCES departments(id) ON DELETE SET NULL,
    base_salary NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Employees Table
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(30),
    department_id INT REFERENCES departments(id) ON DELETE SET NULL,
    position_id INT REFERENCES positions(id) ON DELETE SET NULL,
    salary NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    status VARCHAR(20) NOT NULL DEFAULT 'Active', -- Active, On Leave, Terminated
    hire_date DATE DEFAULT CURRENT_DATE,
    profile_pic TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 4. Attendance Table
CREATE TABLE IF NOT EXISTS attendance (
    id SERIAL PRIMARY KEY,
    employee_id INT REFERENCES employees(id) ON DELETE CASCADE,
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    check_in TIME,
    check_out TIME,
    status VARCHAR(20) NOT NULL DEFAULT 'Present', -- Present, Absent, Late, Half Day
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_emp_date UNIQUE (employee_id, date)
);

-- 5. Leaves Table
CREATE TABLE IF NOT EXISTS leaves (
    id SERIAL PRIMARY KEY,
    employee_id INT REFERENCES employees(id) ON DELETE CASCADE,
    leave_type VARCHAR(50) NOT NULL, -- Annual, Sick, Maternity, Unpaid
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'Pending', -- Pending, Approved, Rejected
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 6. Payroll Table
CREATE TABLE IF NOT EXISTS payroll (
    id SERIAL PRIMARY KEY,
    employee_id INT REFERENCES employees(id) ON DELETE CASCADE,
    pay_period VARCHAR(50) NOT NULL, -- e.g. "July 2026"
    basic_salary NUMERIC(10, 2) NOT NULL,
    bonuses NUMERIC(10, 2) DEFAULT 0.00,
    deductions NUMERIC(10, 2) DEFAULT 0.00,
    net_salary NUMERIC(10, 2) NOT NULL,
    payment_status VARCHAR(20) DEFAULT 'Paid', -- Paid, Pending
    payment_date DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Seed Initial Data
INSERT INTO departments (name, code, manager_name, budget) VALUES
('Engineering', 'ENG', 'Alex Rivera', 250000.00),
('Human Resources', 'HR', 'Sarah Connor', 90000.00),
('Marketing', 'MKT', 'David Miller', 120000.00),
('Sales', 'SLS', 'Elena Rostova', 180000.00),
('Design', 'DSG', 'Marcus Vance', 110000.00)
ON CONFLICT DO NOTHING;

INSERT INTO positions (title, department_id, base_salary, description) VALUES
('Senior Software Engineer', 1, 120000.00, 'Leads backend and architecture projects'),
('HR Specialist', 2, 65000.00, 'Handles talent acquisition and employee relations'),
('Marketing Lead', 3, 85000.00, 'Manages digital marketing and brand strategy'),
('Sales Executive', 4, 75000.00, 'Drives product sales and client outreach'),
('UI/UX Designer', 5, 90000.00, 'Crafts intuitive product interfaces and design systems')
ON CONFLICT DO NOTHING;

INSERT INTO employees (first_name, last_name, email, phone, department_id, position_id, salary, status, hire_date, profile_pic) VALUES
('Jane', 'Doe', 'jane.doe@javagoat.hr', '+1 555-0192', 1, 1, 125000.00, 'Active', '2024-01-15', NULL),
('John', 'Smith', 'john.smith@javagoat.hr', '+1 555-0184', 2, 2, 65000.00, 'Active', '2024-03-10', NULL),
('Alice', 'Johnson', 'alice.johnson@javagoat.hr', '+1 555-0143', 3, 3, 85000.00, 'Active', '2024-06-01', NULL),
('Bob', 'Williams', 'bob.williams@javagoat.hr', '+1 555-0177', 4, 4, 75000.00, 'On Leave', '2024-09-20', NULL),
('Emma', 'Watson', 'emma.watson@javagoat.hr', '+1 555-0165', 5, 5, 92000.00, 'Active', '2025-02-01', NULL)
ON CONFLICT DO NOTHING;

INSERT INTO attendance (employee_id, date, check_in, check_out, status) VALUES
(1, CURRENT_DATE, '08:55:00', '17:05:00', 'Present'),
(2, CURRENT_DATE, '09:00:00', '17:00:00', 'Present'),
(3, CURRENT_DATE, '09:15:00', '17:30:00', 'Late'),
(4, CURRENT_DATE, NULL, NULL, 'Absent'),
(5, CURRENT_DATE, '08:45:00', '16:45:00', 'Present')
ON CONFLICT DO NOTHING;

INSERT INTO leaves (employee_id, leave_type, start_date, end_date, reason, status) VALUES
(4, 'Annual', '2026-07-15', '2026-07-25', 'Family vacation', 'Approved'),
(2, 'Sick', '2026-07-10', '2026-07-11', 'Flu symptoms', 'Approved'),
(1, 'Unpaid', '2026-08-01', '2026-08-05', 'Personal project', 'Pending')
ON CONFLICT DO NOTHING;

INSERT INTO payroll (employee_id, pay_period, basic_salary, bonuses, deductions, net_salary, payment_status) VALUES
(1, 'June 2026', 10416.67, 1000.00, 2000.00, 9416.67, 'Paid'),
(2, 'June 2026', 5416.67, 500.00, 1000.00, 4916.67, 'Paid'),
(3, 'June 2026', 7083.33, 750.00, 1400.00, 6433.33, 'Paid'),
(4, 'June 2026', 6250.00, 0.00, 1200.00, 5050.00, 'Paid'),
(5, 'June 2026', 7666.67, 800.00, 1500.00, 6966.67, 'Paid')
ON CONFLICT DO NOTHING;
