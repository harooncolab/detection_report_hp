
import logging
import pymysql

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="app.log",
    filemode="a"
)

class DatabaseHandler:
    def __init__(self, host, user, password, database):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.cursor = None

    def connect(self):
        try:
            self.connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                db=self.database
            )
            self.cursor = self.connection.cursor()
            print("✅ Connected to database successfully")
            return True
        except Exception as e:
            print(f"❌ Exception at <DBConnection>: {e}")
            logging.exception("DB connection failed")
            return False

    def close(self):
        if self.connection:
            try:
                self.connection.commit()
                if self.cursor:
                    self.cursor.close()
                self.connection.close()
                print("✅ Database connection closed.")
            except Exception as e:
                logging.exception(f"Error closing DB connection: {e}")

    def fetch_all_images_by_header_id(self, header_id):
        """
        Existing method (kept)
        """
        try:
            if not self.connection or not self.cursor:
                if not self.connect():
                    logging.error("Database connection failed")
                    return []

            sql = """
                SELECT imagePath, predictedAi
                FROM ai_rollbody
                WHERE roll_header_id = %s
            """
            self.cursor.execute(sql, (header_id,))
            rows = self.cursor.fetchall()
            logging.info(f"✅ Fetched {len(rows)} image results for header ID: {header_id}")
            return rows

        except Exception as e:
            logging.exception(f"❌ Error fetching image data: {e}")
            return []

    def fetch_polygon_rect_faults_by_roll_header(self, roll_header_id):
        """
        Fetch ALL rows from old_db where fault_name LIKE '%stain%'.
        If query fails, print SQL and error.
        """
        try:
            if not self.connection or not self.cursor:
                if not self.connect():
                    print("❌ Database connection failed")
                    return []

            sql = """
                SELECT image_path, boundary_points, fault_name
                FROM evs.evs_annotation_tile_view
                WHERE roll_header_id = %s
                AND fault_id NOT IN (50, 51)
            """
            params = (roll_header_id,)

            print("🔎 Executing SQL:")
            print(sql)
            print("🔎 Params:", params)

            self.cursor.execute(sql, params)

            rows = self.cursor.fetchall()

            print(f"✅ Total rows fetched from DB: {len(rows)}")

            return rows

        except Exception as e:
            print("❌ QUERY ERROR OCCURRED")
            print("SQL:", sql)
            print("Params:", params)
            print("Error:", str(e))
            return []
    def fetch_polygon_rows_by_fault_id(self, fault_id):
        """
        Fetch ALL rows from old_db where fault_name LIKE '%stain%'.
        If query fails, print SQL and error.
        """
        try:
            if not self.connection or not self.cursor:
                if not self.connect():
                    print("❌ Database connection failed")
                    return []

            sql = """
                SELECT image_path, boundary_points, fault_name
                FROM evs.evs_annotation_tile_view
                WHERE fault_id = %s
                AND annotation_type_id=101489712736239617
            """
            params = (fault_id,)

            print("🔎 Executing SQL:")
            print(sql)
            print("🔎 Params:", params)

            self.cursor.execute(sql, params)

            rows = self.cursor.fetchall()

            print(f"✅ Total rows fetched from DB: {len(rows)}")

            return rows

        except Exception as e:
            print("❌ QUERY ERROR OCCURRED")
            print("SQL:", sql)
            print("Params:", params)
            print("Error:", str(e))
            return []

    def fetch_polygon_rect_faults_by_fault_id(self, fault_id, annotation_type_id=None):
        """
        Fetch polygon/rect faults by fault_id (instead of roll_header_id).
        If annotation_type_id is provided, it will be applied as a filter.

        Excludes fault_id 50 and 51 only if YOU want; right now, since you're fetching
        by a specific fault_id, we do not exclude anything (except if you pass 50/51 yourself).
        """
        try:
            if not self.connection or not self.cursor:
                if not self.connect():
                    logging.error("Database connection failed")
                    return []

            sql = """
                SELECT image_path, boundary_points, fault_name
                FROM evs.evs_annotation_tile_view
                WHERE fault_id = %s
                AND image_path IS NOT NULL
                AND boundary_points IS NOT NULL
            """

            params = [fault_id]

            # Optional filter
            if annotation_type_id is not None:
                sql += " AND annotation_type_id = %s"
                params.append(annotation_type_id)

            self.cursor.execute(sql, tuple(params))
            rows = self.cursor.fetchall()

            logging.info(f"✅ Fetched {len(rows)} rows for fault_id={fault_id} (annotation_type_id={annotation_type_id})")
            return rows

        except Exception as e:
            logging.exception(f"❌ Error fetching by fault_id: {e}")
            return []
