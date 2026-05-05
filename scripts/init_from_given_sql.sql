-- =========================
-- ROLES
-- =========================
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- =========================
-- USERS
-- =========================
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(200) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(200) UNIQUE,
    role_id INTEGER REFERENCES roles(id),
    access_code VARCHAR(50) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- EQUIPMENT
-- =========================
CREATE TABLE equipment (
    id SERIAL PRIMARY KEY,
    number VARCHAR(50) UNIQUE NOT NULL,
    model VARCHAR(100) NOT NULL,
    commissioning_date DATE,
    status VARCHAR(50)
);

-- =========================
-- SENSOR TYPES
-- =========================
CREATE TABLE sensor_types (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    unit VARCHAR(20),
    normal_min FLOAT,
    normal_max FLOAT
);

-- =========================
-- SENSORS (привязка к оборудованию)
-- =========================
CREATE TABLE sensors (
    id SERIAL PRIMARY KEY,
    equipment_id INTEGER REFERENCES equipment(id) ON DELETE CASCADE,
    sensor_type_id INTEGER REFERENCES sensor_types(id),
    name VARCHAR(50)
);

-- =========================
-- SENSOR DATA (показания)
-- =========================
CREATE TABLE sensor_data (
    id SERIAL PRIMARY KEY,
    sensor_id INTEGER REFERENCES sensors(id) ON DELETE CASCADE,
    value FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- REQUESTS (заявки)
-- =========================
CREATE TABLE requests (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    equipment_id INTEGER REFERENCES equipment(id),
    description TEXT,
    status VARCHAR(50) DEFAULT 'Создана',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- TASKS (задачи мастерам)
-- =========================
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    request_id INTEGER REFERENCES requests(id) ON DELETE CASCADE,
    master_id INTEGER REFERENCES users(id),
    status VARCHAR(50) DEFAULT 'Назначена',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- REPORTS (отчёты)
-- =========================
CREATE TABLE reports (
    id SERIAL PRIMARY KEY,
    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
    report_type VARCHAR(100),
    file_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
