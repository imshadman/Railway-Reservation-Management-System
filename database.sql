DROP DATABASE IF EXISTS Reservation_Management_System;
CREATE DATABASE Reservation_Management_System;
USE Reservation_Management_System;

CREATE TABLE IF NOT EXISTS users (
	user_id VARCHAR(20) PRIMARY KEY,
	password VARCHAR(50),
    name VARCHAR(50),
    email VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS train (
    train_code VARCHAR(10) PRIMARY KEY,
    train_number INT,
    train_name VARCHAR(50),
    base_price DECIMAL(10, 2) DEFAULT 500.00
);

CREATE TABLE IF NOT EXISTS station (
    station_code VARCHAR(10) PRIMARY KEY,
    station_name VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS ticket (
    pnr VARCHAR(20) PRIMARY KEY,
    user_id VARCHAR(20),
    journey_date DATE,
    start_code VARCHAR(10),
    destination_code VARCHAR(10),
    train_code VARCHAR(10),
    status VARCHAR(20) DEFAULT 'Confirmed',
    digital_signature VARCHAR(255), /* NEW: HMAC Signatures */
    total_fare DECIMAL(10,2) DEFAULT 0.00,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (train_code) REFERENCES train(train_code),
    FOREIGN KEY (start_code) REFERENCES station(station_code),
    FOREIGN KEY (destination_code) REFERENCES station(station_code)
);

CREATE TABLE IF NOT EXISTS passengers (
    passenger_id INT AUTO_INCREMENT PRIMARY KEY,
    pnr VARCHAR(20),
    passenger_name VARCHAR(50),
    gender VARCHAR(10),
    age INT,
    FOREIGN KEY (pnr) REFERENCES ticket(pnr)
);

CREATE TABLE IF NOT EXISTS routes (
    route_id INT AUTO_INCREMENT PRIMARY KEY,
    train_code VARCHAR(10),
    station_code VARCHAR(10),
    station_order INT,
    platform_no INT,
    departure_time TIME,
    arrival_time TIME,
    halt_time INT,
    FOREIGN KEY (train_code) REFERENCES train(train_code),
    FOREIGN KEY (station_code) REFERENCES station(station_code)
);

CREATE TABLE IF NOT EXISTS coaches (
    coach_id INT AUTO_INCREMENT PRIMARY KEY,
    train_code VARCHAR(10),
    coach_no VARCHAR(10),
    coach_type VARCHAR(20),
    FOREIGN KEY (train_code) REFERENCES train(train_code)
);

CREATE TABLE IF NOT EXISTS berth_pricing (
    berth_type VARCHAR(20) PRIMARY KEY,
    multiplier DECIMAL(4,2)
);

CREATE TABLE IF NOT EXISTS seats (
    seat_id INT AUTO_INCREMENT PRIMARY KEY,
    coach_id INT,
    seat_no INT,
    berth_type VARCHAR(20),
    cabin_no INT DEFAULT 1,
    status VARCHAR(20) DEFAULT 'Available',
    locked_until DATETIME DEFAULT NULL,
    FOREIGN KEY (coach_id) REFERENCES coaches(coach_id),
    FOREIGN KEY (berth_type) REFERENCES berth_pricing(berth_type)
);

CREATE TABLE IF NOT EXISTS seat_allocation (
    allocation_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT,
    seat_id INT,
    pnr VARCHAR(20),
    booking_status VARCHAR(20),
    FOREIGN KEY (passenger_id) REFERENCES passengers(passenger_id),
    FOREIGN KEY (seat_id) REFERENCES seats(seat_id),
    FOREIGN KEY (pnr) REFERENCES ticket(pnr)
);


INSERT IGNORE INTO users (user_id, password, name, email) VALUES
('u1001', 'rahul@123', 'Rahul Sharma', 'rahul@example.com'),
('u1002', 'aisha@456', 'Aisha Khan', 'aisha@example.com'),
('u1003', 'arjun@789', 'Arjun Patil', 'arjun@example.com'),
('u1004', 'neha@321', 'Neha Gupta', 'neha@example.com'),
('u1005', 'imran@654', 'Imran Sheikh', 'imran@example.com');

INSERT IGNORE INTO train (train_code, train_number, train_name, base_price) VALUES
('t12951', 12951, 'Mumbai Rajdhani Express', 1200.00),
('t12952', 12952, 'New Delhi Rajdhani Express', 1200.00),
('t12002', 12002, 'Shatabdi Express', 800.00),
('t12627', 12627, 'Karnataka Express', 600.00),
('t16316', 16316, 'Kochi Express', 500.00);

INSERT IGNORE INTO station (station_code, station_name) VALUES
('bct', 'Mumbai Central'),
('ndls', 'New Delhi'),
('pune', 'Pune Junction'),
('bpl', 'Bhopal Junction'),
('sbc', 'Bangalore City'),
('ers', 'Ernakulam Junction'),
('csmt', 'Chhatrapati Shivaji Terminus');

INSERT IGNORE INTO routes (train_code, station_code, station_order, platform_no, departure_time, arrival_time, halt_time) VALUES
('t12951', 'bct', 1, 4, '16:35:00', '16:45:00', 10),
('t12951', 'ndls', 2, 5, '08:30:00', '08:40:00', 10),
('t12627', 'pune', 1, 6, '05:30:00', '05:40:00', 10),
('t12627', 'sbc', 2, 2, '20:10:00', '20:20:00', 10),
('t12002', 'csmt', 1, 1, '06:00:00', '06:05:00', 5),
('t12002', 'bpl', 2, 3, '14:30:00', '14:40:00', 10),
('t16316', 'sbc', 1, 2, '18:00:00', '18:10:00', 10),
('t16316', 'ers', 2, 3, '09:30:00', '09:40:00', 10);

INSERT IGNORE INTO coaches (coach_id, train_code, coach_no, coach_type) VALUES
(1, 't12951', 'a1', 'AC 2-Tier'),
(2, 't12951', 'b1', 'AC 3-Tier'),
(3, 't12627', 's1', 'Sleeper'),
(4, 't12002', 'c1', 'Chair Car'),
(5, 't16316', 'g1', 'General'),
(6, 't12951', 's1', 'Sleeper'),
(7, 't12951', 's2', 'Sleeper'),
(8, 't12951', 'c1', 'Chair Car');

INSERT IGNORE INTO berth_pricing (berth_type, multiplier) VALUES
('Lower', 1.20),
('Middle', 1.00),
('Upper', 0.90),
('Side Lower', 1.15),
('Side Upper', 0.85),
('Window', 1.10),
('Aisle', 1.00);

INSERT IGNORE INTO seats (seat_id, coach_id, seat_no, berth_type, cabin_no, status) VALUES
-- Coach 1 (AC 2)
(1, 1, 1, 'Lower', 1, 'Available'),
(2, 1, 2, 'Upper', 1, 'Available'),
(3, 1, 3, 'Lower', 1, 'Available'),
(4, 1, 4, 'Upper', 1, 'Available'),
(5, 1, 5, 'Side Lower', 1, 'Available'),
(6, 1, 6, 'Side Upper', 1, 'Available'),
(7, 1, 7, 'Lower', 2, 'Available'),
(8, 1, 8, 'Upper', 2, 'Available'),

-- Coach 2 (AC 3)
(9, 2, 1, 'Lower', 1, 'Available'),
(10, 2, 2, 'Middle', 1, 'Available'),
(11, 2, 3, 'Upper', 1, 'Available'),
(12, 2, 4, 'Lower', 1, 'Available'),
(13, 2, 5, 'Middle', 1, 'Available'),
(14, 2, 6, 'Upper', 1, 'Available'),

-- Coach 3 (Sleeper)
(15, 3, 22, 'Lower', 3, 'Available'),
(16, 3, 23, 'Upper', 3, 'Available'),

-- Coach 4 (Chair Car)
(17, 4, 5, 'Window', 1, 'Available'),
(18, 4, 6, 'Aisle', 1, 'Available'),

-- Coach 5 (General)
(19, 5, 30, 'Window', 1, 'Available'),

-- Coach 6 (Sleeper)
(20, 6, 1, 'Lower', 1, 'Available'), (21, 6, 2, 'Middle', 1, 'Available'), (22, 6, 3, 'Upper', 1, 'Available'),
(23, 6, 4, 'Lower', 2, 'Available'), (24, 6, 5, 'Middle', 2, 'Available'), (25, 6, 6, 'Upper', 2, 'Available'),

-- Coach 7 (Sleeper)
(26, 7, 1, 'Lower', 1, 'Available'), (27, 7, 2, 'Middle', 1, 'Available'), (28, 7, 3, 'Upper', 1, 'Available'),
(29, 7, 4, 'Lower', 2, 'Available'), (30, 7, 5, 'Middle', 2, 'Available'), (31, 7, 6, 'Upper', 2, 'Available'),

-- Coach 8 (Chair Car for Rajdhani)
(32, 8, 1, 'Window', 1, 'Available'), (33, 8, 2, 'Aisle', 1, 'Available'),
(34, 8, 3, 'Window', 2, 'Available'), (35, 8, 4, 'Aisle', 2, 'Available');



INSERT IGNORE INTO train (train_code, train_number, train_name, base_price) VALUES
('t80001', 80001, 'Bharat Darshan Northbound', 1500.00),
('t80002', 80002, 'Bharat Darshan Southbound', 1500.00);

INSERT IGNORE INTO routes (train_code, station_code, station_order, platform_no, departure_time, arrival_time, halt_time) VALUES
('t80001', 'ers', 1, 1, '05:00:00', '05:00:00', 0),
('t80001', 'sbc', 2, 3, '15:00:00', '15:30:00', 30),
('t80001', 'pune', 3, 2, '06:00:00', '06:15:00', 15),
('t80001', 'csmt', 4, 5, '09:30:00', '09:45:00', 15),
('t80001', 'bct', 5, 1, '10:15:00', '10:30:00', 15),
('t80001', 'bpl', 6, 4, '22:00:00', '22:20:00', 20),
('t80001', 'ndls', 7, 8, '08:00:00', '08:00:00', 0),

('t80002', 'ndls', 1, 8, '18:00:00', '18:00:00', 0),
('t80002', 'bpl', 2, 4, '04:00:00', '04:20:00', 20),
('t80002', 'bct', 3, 1, '16:00:00', '16:15:00', 15),
('t80002', 'csmt', 4, 5, '16:45:00', '17:00:00', 15),
('t80002', 'pune', 5, 2, '20:30:00', '20:45:00', 15),
('t80002', 'sbc', 6, 3, '11:00:00', '11:30:00', 30),
('t80002', 'ers', 7, 1, '21:00:00', '21:00:00', 0);

INSERT IGNORE INTO coaches (coach_id, train_code, coach_no, coach_type) VALUES
(9, 't80001', 'A1', 'AC 2-Tier'),
(10, 't80001', 'B1', 'AC 3-Tier'),
(11, 't80001', 'S1', 'Sleeper'),
(12, 't80002', 'A1', 'AC 2-Tier'),
(13, 't80002', 'B1', 'AC 3-Tier'),
(14, 't80002', 'S1', 'Sleeper');

INSERT IGNORE INTO seats (seat_id, coach_id, seat_no, berth_type, cabin_no, status) VALUES
(50, 9, 1, 'Lower', 1, 'Available'),
(51, 9, 2, 'Middle', 1, 'Available'),
(52, 9, 3, 'Upper', 1, 'Available'),
(53, 9, 4, 'Side Lower', 1, 'Available'),
(54, 9, 5, 'Side Upper', 1, 'Available'),
(55, 9, 6, 'Lower', 1, 'Available'),
(56, 9, 1, 'Lower', 2, 'Available'),
(57, 9, 2, 'Middle', 2, 'Available'),
(58, 9, 3, 'Upper', 2, 'Available'),
(59, 9, 4, 'Side Lower', 2, 'Available'),
(60, 9, 5, 'Side Upper', 2, 'Available'),
(61, 9, 6, 'Lower', 2, 'Available'),
(62, 9, 1, 'Lower', 3, 'Available'),
(63, 9, 2, 'Middle', 3, 'Available'),
(64, 9, 3, 'Upper', 3, 'Available'),
(65, 9, 4, 'Side Lower', 3, 'Available'),
(66, 9, 5, 'Side Upper', 3, 'Available'),
(67, 9, 6, 'Lower', 3, 'Available'),
(68, 10, 1, 'Lower', 1, 'Available'),
(69, 10, 2, 'Middle', 1, 'Available'),
(70, 10, 3, 'Upper', 1, 'Available'),
(71, 10, 4, 'Side Lower', 1, 'Available'),
(72, 10, 5, 'Side Upper', 1, 'Available'),
(73, 10, 6, 'Lower', 1, 'Available'),
(74, 10, 1, 'Lower', 2, 'Available'),
(75, 10, 2, 'Middle', 2, 'Available'),
(76, 10, 3, 'Upper', 2, 'Available'),
(77, 10, 4, 'Side Lower', 2, 'Available'),
(78, 10, 5, 'Side Upper', 2, 'Available'),
(79, 10, 6, 'Lower', 2, 'Available'),
(80, 10, 1, 'Lower', 3, 'Available'),
(81, 10, 2, 'Middle', 3, 'Available'),
(82, 10, 3, 'Upper', 3, 'Available'),
(83, 10, 4, 'Side Lower', 3, 'Available'),
(84, 10, 5, 'Side Upper', 3, 'Available'),
(85, 10, 6, 'Lower', 3, 'Available'),
(86, 11, 1, 'Lower', 1, 'Available'),
(87, 11, 2, 'Middle', 1, 'Available'),
(88, 11, 3, 'Upper', 1, 'Available'),
(89, 11, 4, 'Side Lower', 1, 'Available'),
(90, 11, 5, 'Side Upper', 1, 'Available'),
(91, 11, 6, 'Lower', 1, 'Available'),
(92, 11, 1, 'Lower', 2, 'Available'),
(93, 11, 2, 'Middle', 2, 'Available'),
(94, 11, 3, 'Upper', 2, 'Available'),
(95, 11, 4, 'Side Lower', 2, 'Available'),
(96, 11, 5, 'Side Upper', 2, 'Available'),
(97, 11, 6, 'Lower', 2, 'Available'),
(98, 11, 1, 'Lower', 3, 'Available'),
(99, 11, 2, 'Middle', 3, 'Available'),
(100, 11, 3, 'Upper', 3, 'Available'),
(101, 11, 4, 'Side Lower', 3, 'Available'),
(102, 11, 5, 'Side Upper', 3, 'Available'),
(103, 11, 6, 'Lower', 3, 'Available'),
(104, 12, 1, 'Lower', 1, 'Available'),
(105, 12, 2, 'Middle', 1, 'Available'),
(106, 12, 3, 'Upper', 1, 'Available'),
(107, 12, 4, 'Side Lower', 1, 'Available'),
(108, 12, 5, 'Side Upper', 1, 'Available'),
(109, 12, 6, 'Lower', 1, 'Available'),
(110, 12, 1, 'Lower', 2, 'Available'),
(111, 12, 2, 'Middle', 2, 'Available'),
(112, 12, 3, 'Upper', 2, 'Available'),
(113, 12, 4, 'Side Lower', 2, 'Available'),
(114, 12, 5, 'Side Upper', 2, 'Available'),
(115, 12, 6, 'Lower', 2, 'Available'),
(116, 12, 1, 'Lower', 3, 'Available'),
(117, 12, 2, 'Middle', 3, 'Available'),
(118, 12, 3, 'Upper', 3, 'Available'),
(119, 12, 4, 'Side Lower', 3, 'Available'),
(120, 12, 5, 'Side Upper', 3, 'Available'),
(121, 12, 6, 'Lower', 3, 'Available'),
(122, 13, 1, 'Lower', 1, 'Available'),
(123, 13, 2, 'Middle', 1, 'Available'),
(124, 13, 3, 'Upper', 1, 'Available'),
(125, 13, 4, 'Side Lower', 1, 'Available'),
(126, 13, 5, 'Side Upper', 1, 'Available'),
(127, 13, 6, 'Lower', 1, 'Available'),
(128, 13, 1, 'Lower', 2, 'Available'),
(129, 13, 2, 'Middle', 2, 'Available'),
(130, 13, 3, 'Upper', 2, 'Available'),
(131, 13, 4, 'Side Lower', 2, 'Available'),
(132, 13, 5, 'Side Upper', 2, 'Available'),
(133, 13, 6, 'Lower', 2, 'Available'),
(134, 13, 1, 'Lower', 3, 'Available'),
(135, 13, 2, 'Middle', 3, 'Available'),
(136, 13, 3, 'Upper', 3, 'Available'),
(137, 13, 4, 'Side Lower', 3, 'Available'),
(138, 13, 5, 'Side Upper', 3, 'Available'),
(139, 13, 6, 'Lower', 3, 'Available'),
(140, 14, 1, 'Lower', 1, 'Available'),
(141, 14, 2, 'Middle', 1, 'Available'),
(142, 14, 3, 'Upper', 1, 'Available'),
(143, 14, 4, 'Side Lower', 1, 'Available'),
(144, 14, 5, 'Side Upper', 1, 'Available'),
(145, 14, 6, 'Lower', 1, 'Available'),
(146, 14, 1, 'Lower', 2, 'Available'),
(147, 14, 2, 'Middle', 2, 'Available'),
(148, 14, 3, 'Upper', 2, 'Available'),
(149, 14, 4, 'Side Lower', 2, 'Available'),
(150, 14, 5, 'Side Upper', 2, 'Available'),
(151, 14, 6, 'Lower', 2, 'Available'),
(152, 14, 1, 'Lower', 3, 'Available'),
(153, 14, 2, 'Middle', 3, 'Available'),
(154, 14, 3, 'Upper', 3, 'Available'),
(155, 14, 4, 'Side Lower', 3, 'Available'),
(156, 14, 5, 'Side Upper', 3, 'Available'),
(157, 14, 6, 'Lower', 3, 'Available');
