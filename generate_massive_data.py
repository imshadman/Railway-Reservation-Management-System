import mysql.connector
import random

DB_CONFIG = {
    'host': 'localhost',
    'database': 'Reservation_Management_System',
    'user': 'root',
    'password': '1234Xyz@1234'
}

def generate_data():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)

    try:
        # 1. Ensure all berth types exist
        berth_types = [
            ('Lower', 1.20), ('Middle', 1.00), ('Upper', 1.10),
            ('Side Lower', 1.15), ('Side Upper', 1.05),
            ('Window', 1.25), ('Aisle', 1.10)
        ]
        for bt, mult in berth_types:
            cursor.execute("INSERT IGNORE INTO berth_pricing (berth_type, multiplier) VALUES (%s, %s)", (bt, mult))

        # 2. Get all trains
        cursor.execute("SELECT train_code, train_name FROM train")
        trains = cursor.fetchall()

        # 3. Wipe existing mapping data (Clean slate as per plan)
        print("Cleaning existing seats and coaches...")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("DELETE FROM seat_allocation")
        cursor.execute("DELETE FROM seats")
        cursor.execute("DELETE FROM coaches")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        for t in trains:
            code = t['train_code']
            name = t['train_name'].lower()
            print(f"Generating rake for {t['train_name']} ({code})...")

            rake = []
            if 'rajdhani' in name:
                rake = [('AC 2-Tier', 2), ('AC 3-Tier', 8), ('AC 2-Tier', 1)]
            elif 'shatabdi' in name:
                rake = [('Chair Car', 12)]
            else:
                rake = [('AC 2-Tier', 1), ('AC 3-Tier', 3), ('Sleeper', 10), ('General', 2)]

            coach_idx = 1
            for coach_type, count in rake:
                type_prefix = coach_type[0] if coach_type != 'Sleeper' else 'S'
                if coach_type == 'AC 3-Tier': type_prefix = 'B'
                if coach_type == 'AC 2-Tier': type_prefix = 'A'
                if coach_type == 'Chair Car': type_prefix = 'C'
                if coach_type == 'General': type_prefix = 'GS'

                for i in range(1, count + 1):
                    coach_no = f"{type_prefix}{i}"
                    cursor.execute("INSERT INTO coaches (train_code, coach_no, coach_type) VALUES (%s, %s, %s)", (code, coach_no, coach_type))
                    coach_id = cursor.lastrowid

                    # Generate Seats for this coach
                    seats_to_insert = []
                    if coach_type == 'Chair Car' or coach_type == 'General':
                        # 70 seats, Window/Aisle
                        for s_no in range(1, 71):
                            bt = 'Window' if s_no % 3 == 0 else 'Aisle'
                            seats_to_insert.append((coach_id, s_no, bt, (s_no-1)//6 + 1, 'Available'))
                    else:
                        # Sleeper / AC - 72 seats (9 cabins of 8)
                        # Bay structure: 1L, 2M, 3U, 4L, 5M, 6U, 7SL, 8SU
                        berths = ['Lower', 'Middle', 'Upper', 'Lower', 'Middle', 'Upper', 'Side Lower', 'Side Upper']
                        if coach_type == 'AC 2-Tier':
                            # 48 seats (8 cabins of 6)
                            # Bay: 1L, 2U, 3L, 4U, 5SL, 6SU
                            berths = ['Lower', 'Upper', 'Lower', 'Upper', 'Side Lower', 'Side Upper']
                            for s_no in range(1, 49):
                                bt = berths[(s_no-1) % 6]
                                seats_to_insert.append((coach_id, s_no, bt, (s_no-1)//6 + 1, 'Available'))
                        else:
                            # AC3 / SL - 72 seats
                            for s_no in range(1, 73):
                                bt = berths[(s_no-1) % 8]
                                seats_to_insert.append((coach_id, s_no, bt, (s_no-1)//8 + 1, 'Available'))

                    # Bulk insert seats for this coach
                    cursor.executemany("INSERT INTO seats (coach_id, seat_no, berth_type, cabin_no, status) VALUES (%s, %s, %s, %s, %s)", seats_to_insert)

        conn.commit()
        print("Success! Realistic data generated for all trains.")

    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    generate_data()
