USE Reservation_Management_System;

INSERT IGNORE INTO coaches (coach_id, train_code, coach_no, coach_type) VALUES
(6, 't12951', 's1', 'Sleeper'),
(7, 't12951', 's2', 'Sleeper'),
(8, 't12951', 'c1', 'Chair Car');

INSERT IGNORE INTO seats (seat_id, coach_id, seat_no, berth_type, cabin_no, status) VALUES
(20, 6, 1, 'Lower', 1, 'Available'),
(21, 6, 2, 'Middle', 1, 'Available'),
(22, 6, 3, 'Upper', 1, 'Available'),
(23, 6, 4, 'Lower', 2, 'Available'),
(24, 6, 5, 'Middle', 2, 'Available'),
(25, 6, 6, 'Upper', 2, 'Available'),
(26, 7, 1, 'Lower', 1, 'Available'),
(27, 7, 2, 'Middle', 1, 'Available'),
(28, 7, 3, 'Upper', 1, 'Available'),
(29, 7, 4, 'Lower', 2, 'Available'),
(30, 7, 5, 'Middle', 2, 'Available'),
(31, 7, 6, 'Upper', 2, 'Available'),
(32, 8, 1, 'Window', 1, 'Available'),
(33, 8, 2, 'Aisle', 1, 'Available'),
(34, 8, 3, 'Window', 2, 'Available'),
(35, 8, 4, 'Aisle', 2, 'Available');
