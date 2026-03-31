import os

sql = """
-- ==========================================
-- PAN-INDIA SUPER TRAINS (CONNECTS ALL STATIONS)
-- ==========================================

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

-- Generate Seats Dynamically
INSERT IGNORE INTO seats (seat_id, coach_id, seat_no, berth_type, cabin_no, status) VALUES
"""

seat_id_counter = 50
inserts = []
for coach_idx, coach_id in enumerate([9, 10, 11, 12, 13, 14]):
    for cabin in range(1, 4):
        # Generates exactly 6 standard seats per cabin
        inserts.append(f"({seat_id_counter}, {coach_id}, 1, 'Lower', {cabin}, 'Available')")
        inserts.append(f"({seat_id_counter+1}, {coach_id}, 2, 'Middle', {cabin}, 'Available')")
        inserts.append(f"({seat_id_counter+2}, {coach_id}, 3, 'Upper', {cabin}, 'Available')")
        inserts.append(f"({seat_id_counter+3}, {coach_id}, 4, 'Side Lower', {cabin}, 'Available')")
        inserts.append(f"({seat_id_counter+4}, {coach_id}, 5, 'Side Upper', {cabin}, 'Available')")
        inserts.append(f"({seat_id_counter+5}, {coach_id}, 6, 'Lower', {cabin}, 'Available')")
        seat_id_counter += 6

sql += ",\n".join(inserts) + ";\n"

# Only append if not already in database.sql
with open(r"c:\Study\Project\DBMS\database.sql", "r") as f:
    content = f.read()

if "t80001" not in content:
    with open(r"c:\Study\Project\DBMS\database.sql", "a") as f:
        f.write(sql)
    print("Database SQL updated. Committing to MySQL...")
    os.system('cmd.exe /c "mysql -u root -p1234Xyz@1234 Reservation_Management_System < c:\Study\Project\DBMS\database.sql"')
else:
    print("Trains already deeply injected!")
