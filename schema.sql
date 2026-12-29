CREATE DATABASE IF NOT EXISTS netpulse_expo_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE netpulse_expo_db;

CREATE TABLE IF NOT EXISTS users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('student','admin') NOT NULL DEFAULT 'student',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS network_measurements (
  measurement_id INT AUTO_INCREMENT PRIMARY KEY,
  location_label VARCHAR(100) NOT NULL,
  latency_ms DECIMAL(10,2) NOT NULL,
  jitter_ms DECIMAL(10,2) NOT NULL,
  packet_loss DECIMAL(6,2) NOT NULL,
  dns_ms DECIMAL(10,2) NOT NULL,
  availability TINYINT(1) NOT NULL DEFAULT 1,
  source_label VARCHAR(30) NOT NULL DEFAULT 'SIMULATED',
  measured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  created_by INT NULL,
  CONSTRAINT fk_measurement_user FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS student_reports (
  report_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  location_label VARCHAR(100) NOT NULL,
  category VARCHAR(80) NOT NULL,
  description TEXT NOT NULL,
  status ENUM('Pending','Investigating','Resolved') NOT NULL DEFAULT 'Pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_report_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS anomaly_alerts (
  alert_id INT AUTO_INCREMENT PRIMARY KEY,
  measurement_id INT NOT NULL,
  anomaly_type VARCHAR(100) NOT NULL,
  severity ENUM('Low','Medium','High') NOT NULL,
  description TEXT NOT NULL,
  detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_alert_measurement FOREIGN KEY (measurement_id) REFERENCES network_measurements(measurement_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS report_correlations (
  correlation_id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  alert_id INT NOT NULL,
  matching_reason VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY unique_report_alert (report_id, alert_id),
  CONSTRAINT fk_corr_report FOREIGN KEY (report_id) REFERENCES student_reports(report_id) ON DELETE CASCADE,
  CONSTRAINT fk_corr_alert FOREIGN KEY (alert_id) REFERENCES anomaly_alerts(alert_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS audit_logs (
  log_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  action VARCHAR(150) NOT NULL,
  details VARCHAR(255) NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);
