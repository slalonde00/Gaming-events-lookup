import sqlite3
from config import AppConfig


class DatabaseManager:
    def __init__(self, db_file: str = AppConfig.DB_FILE):
        self.db_file = db_file
        self.init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                city TEXT NOT NULL,
                venue TEXT NOT NULL,
                address TEXT NOT NULL,
                date_time TEXT NOT NULL,
                cost TEXT NOT NULL,
                meetup_spot TEXT NOT NULL,
                spots_available INTEGER NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL,
                user_name TEXT NOT NULL,
                party_size INTEGER NOT NULL,
                FOREIGN KEY (event_id) REFERENCES events (id)
            )
        """)

        cursor.execute("SELECT COUNT(*) FROM events")
        if cursor.fetchone()[0] == 0:
            real_local_events = [
                (
                    "evt_lav_01",
                    "Mario Kart Tournament",
                    "Video Game Tournament",
                    "Laval",
                    "Bibliothèque Émile-Nelligan",
                    "325 Bd Cartier O, Laval-des-Rapides, QC",
                    "Tuesday, Dec 15, 2026 | 6:30 PM - 7:30 PM",
                    "Free",
                    "Main lobby entrance near the front desk",
                    6,
                ),
                (
                    "evt_lav_02",
                    "Rencontre de jeux de société",
                    "Board Games",
                    "Laval",
                    "Bibliothèque Émile-Nelligan",
                    "325 Bd Cartier O, Laval-des-Rapides, QC",
                    "Thursday, Dec 17, 2026 | 1:30 PM",
                    "Free",
                    "Community gaming tables on the main floor",
                    8,
                ),
                (
                    "evt_lav_03",
                    "Hobby Con (Pokémon & TCG Collectibles)",
                    "Trading Card Games & Convention",
                    "Laval",
                    "Embassy Plaza",
                    "1003 Bd Curé-Labelle, Chomedey, Laval, QC",
                    "Sunday, Dec 20, 2026 | 10:00 AM - 5:00 PM",
                    "Ticketed / Varies",
                    "Main hall registration & trading area",
                    10,
                ),
                (
                    "evt_lav_04",
                    "Randolph Pub Ludique Gaming & Quiz Night",
                    "Board Games & Social",
                    "Laval",
                    "Randolph Pub Ludique Centropolis",
                    "490 Prom. du Centropolis, Laval, QC",
                    "Daily / Weekly (Mon-Thu 5PM-12AM, Fri-Sun 12PM-2AM)",
                    "$9.50 + tax gaming access",
                    "Main bar host stand inside Centropolis",
                    6,
                ),
                (
                    "evt_mtl_01",
                    "Riftbound: Nexus Night Casual",
                    "Card Game Night",
                    "Montreal",
                    "Jeux Ludold",
                    "6620 Bd des Galeries d'Anjou, Anjou, Montreal, QC",
                    "Wednesday, Dec 16, 2026 | 7:00 PM - 10:00 PM",
                    "Free",
                    "Play area tables at the back of the store",
                    8,
                ),
                (
                    "evt_mtl_02",
                    "Magic: The Gathering Casual Commander",
                    "Card Game Night",
                    "Montreal",
                    "Jeux Ludold",
                    "6620 Bd des Galeries d'Anjou, Anjou, Montreal, QC",
                    "Friday, Dec 18, 2026 | 7:00 PM - 10:00 PM",
                    "Free",
                    "Commander pods near the front counter",
                    10,
                ),
                (
                    "evt_mtl_03",
                    "Friday Smash Bros & FGC Weekly",
                    "Esports & Fighting Games",
                    "Montreal",
                    "Montreal Gaming Centre",
                    "372 Sainte-Catherine St. West, Door 218, Montreal, QC",
                    "Every Friday | 6:00 PM - 11:00 PM",
                    "Venue/Bracket Fee",
                    "Main tournament setup desk",
                    6,
                ),
                (
                    "evt_mtl_04",
                    "Weekly Card & Tabletop Duels",
                    "Trading Card Games",
                    "Montreal",
                    "Card Brawlers",
                    "7105 R. Saint-Denis Unit 202, Montreal, QC",
                    "Tue-Fri 11AM-10PM, Sat-Sun 10AM-5PM",
                    "Varies by event",
                    "Second floor entrance counter",
                    8,
                ),
                (
                    "evt_mtl_05",
                    "Montréal Games Meetup (Strategy & Tabletop)",
                    "Board Games",
                    "Montreal",
                    "Various Venues (Face to Face / Old Forum)",
                    "Downtown / Griffintown, Montreal, QC",
                    "Weekly (Mondays & Thursdays at 6:00 PM)",
                    "Free / Purchase 1 drink",
                    "Group organizer table with Meetup sign",
                    5,
                ),
            ]

            cursor.executemany("""
                INSERT INTO events (
                    id, title, category, city, venue, address, date_time, cost, meetup_spot, spots_available
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, real_local_events)

        conn.commit()
        conn.close()

    def get_events_by_city(self, city: str = "") -> list[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()

        if city and city.strip():
            cursor.execute(
                "SELECT * FROM events WHERE LOWER(city) LIKE ?",
                (f"%{city.strip().lower()}%",),
            )
        else:
            cursor.execute("SELECT * FROM events")

        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def create_booking(self, event_id: str, user_name: str, party_size: int = 1) -> dict:
        conn = self._get_connection()
        cursor = conn.cursor()

        clean_id = event_id.strip()
        cursor.execute("SELECT * FROM events WHERE id = ?", (clean_id,))
        event = cursor.fetchone()

        if not event:
            conn.close()
            return {"status": "failed", "reason": f"Invalid event ID: {clean_id}"}

        if event["spots_available"] < party_size:
            conn.close()
            return {
                "status": "failed",
                "reason": f"Only {event['spots_available']} spots left for {event['title']}.",
            }

        new_spots = event["spots_available"] - party_size
        cursor.execute(
            "UPDATE events SET spots_available = ? WHERE id = ?",
            (new_spots, clean_id),
        )
        cursor.execute(
            "INSERT INTO bookings (event_id, user_name, party_size) VALUES (?, ?, ?)",
            (clean_id, user_name, party_size),
        )
        booking_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return {
            "status": "confirmed",
            "booking_id": f"BK-{booking_id:04d}",
            "event_title": event["title"],
            "venue": event["venue"],
            "address": event["address"],
            "date_time": event["date_time"],
            "meetup_spot": event["meetup_spot"],
            "user_name": user_name,
            "party_size": party_size,
            "remaining_spots": new_spots,
        }

    def get_all_bookings(self) -> list[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT b.booking_id, b.user_name, b.party_size, e.title, e.venue, e.date_time, e.meetup_spot
            FROM bookings b
            JOIN events e ON b.event_id = e.id
        """)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows
