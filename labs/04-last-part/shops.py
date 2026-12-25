"""The same small shop in two databases: 5 pieces of one part, and several ways to sell them."""
import os
import random
import sys
import threading
import time
import uuid
from pathlib import Path

if "PROJECT_ID" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-data/env.sh")
os.environ.setdefault("SPANNER_DISABLE_BUILTIN_METRICS", "true")  # keeps the output short
PROJECT, REGION = os.environ["PROJECT_ID"], os.environ["REGION"]
PART, PIECES = "PW-0417", 5
THINKING = 0.5  # seconds between looking at the stock and buying: the card payment, for example


class AlloyDB:
    """PostgreSQL, run by Google. Each buyer has a connection of their own."""

    def __init__(self):
        from google.cloud.alloydbconnector import Connector
        self.connector = Connector(enable_builtin_telemetry=False)
        self.password = (Path.home() / "pellworth-data/.alloydb-password").read_text().strip()
        self.mine = threading.local()

    def connection(self):
        if not hasattr(self.mine, "c"):
            self.mine.c = self.connector.connect(
                f"projects/{PROJECT}/locations/{REGION}/clusters/pellworth-shop/instances/main", "pg8000",
                user="postgres", password=self.password, db="postgres", ip_type="PUBLIC")
        return self.mine.c

    ready = connection

    def run(self, sql, **values):
        cursor = self.connection().cursor()
        cursor.execute(sql, tuple(values.values()))
        return cursor

    def reset(self):
        self.run("CREATE TABLE IF NOT EXISTS stock (part text PRIMARY KEY, pieces int NOT NULL)")
        self.run("CREATE TABLE IF NOT EXISTS sales (sale_id text PRIMARY KEY, part text NOT NULL, buyer int NOT NULL)")
        self.run("DELETE FROM sales")
        self.run("DELETE FROM stock")
        self.run("INSERT INTO stock VALUES (%s, %s)", part=PART, pieces=PIECES)
        self.connection().commit()

    def look(self):
        return self.run("SELECT pieces FROM stock WHERE part = %s", part=PART).fetchone()[0]

    def sell(self, buyer):
        self.run("UPDATE stock SET pieces = pieces - 1 WHERE part = %s", part=PART)
        self.run("INSERT INTO sales VALUES (%s, %s, %s)", id=str(uuid.uuid4()), part=PART, buyer=buyer)

    def together(self, buyer):
        """Look, pay and buy in one transaction, with AlloyDB's normal setting."""
        bought = self.look() > 0
        if bought:
            time.sleep(THINKING)
            self.sell(buyer)
        self.connection().commit()
        return bought, 1

    def strict(self, buyer):
        """The same steps, but ask for the strictest promise. The database may say: start again."""
        from pg8000.exceptions import DatabaseError
        for tries in range(1, 200):
            try:
                self.run("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                bought, _ = self.together(buyer)
                return bought, tries
            except DatabaseError as e:
                self.connection().rollback()
                if e.args[0].get("C") != "40001":  # 40001 means: somebody else was faster, try again
                    raise
                time.sleep(random.random() * 0.2)
        raise RuntimeError("gave up after 200 tries")

    def onestep(self, buyer):
        """Take a piece only if there is one, in a single statement. Pay after that."""
        taken = self.run("UPDATE stock SET pieces = pieces - 1 WHERE part = %s AND pieces > 0", part=PART).rowcount == 1
        if taken:
            self.run("INSERT INTO sales VALUES (%s, %s, %s)", id=str(uuid.uuid4()), part=PART, buyer=buyer)
        self.connection().commit()
        return taken, 1

    def count(self):
        left, sold = self.look(), self.run("SELECT COUNT(*) FROM sales").fetchone()[0]
        self.connection().commit()
        return sold, left

    def close(self):
        self.connector.close()


class Spanner:
    """Google's own database. Its library starts a transaction again by itself."""

    def __init__(self):
        from google.cloud import spanner
        self.types = spanner.param_types
        self.instance = spanner.Client(project=PROJECT).instance("pellworth-shop")
        self.db = self.instance.database("shop")

    def ready(self):
        self.look()

    def reset(self):
        tables = [
            "CREATE TABLE stock (part STRING(20) NOT NULL, pieces INT64 NOT NULL) PRIMARY KEY (part)",
            "CREATE TABLE sales (sale_id STRING(36) NOT NULL, part STRING(20) NOT NULL, buyer INT64 NOT NULL) "
            "PRIMARY KEY (sale_id)"]
        if not self.db.exists():
            self.instance.database("shop", ddl_statements=tables).create().result(300)

        def fill(t):
            t.execute_update("DELETE FROM sales WHERE true")
            t.execute_update("DELETE FROM stock WHERE true")
            t.execute_update("INSERT INTO stock (part, pieces) VALUES (@part, @pieces)", params={"part": PART, "pieces": PIECES},
                             param_types={"part": self.types.STRING, "pieces": self.types.INT64})
        self.db.run_in_transaction(fill)

    def read(self, where):
        return list(where.execute_sql("SELECT pieces FROM stock WHERE part = @part", params={"part": PART},
                                      param_types={"part": self.types.STRING}))[0][0]

    def look(self):
        with self.db.snapshot() as now:
            return self.read(now)

    def sell(self, t, buyer):
        t.execute_update("UPDATE stock SET pieces = pieces - 1 WHERE part = @part", params={"part": PART},
                         param_types={"part": self.types.STRING})
        t.execute_update("INSERT INTO sales (sale_id, part, buyer) VALUES (@id, @part, @buyer)",
                         params={"id": str(uuid.uuid4()), "part": PART, "buyer": buyer},
                         param_types={"id": self.types.STRING, "part": self.types.STRING, "buyer": self.types.INT64})

    def together(self, buyer):
        """Look, pay and buy in one transaction, with Spanner's normal setting."""
        tries = 0

        def steps(t):
            nonlocal tries
            tries += 1
            if self.read(t) <= 0:
                return False
            time.sleep(THINKING)
            self.sell(t, buyer)
            return True
        return self.db.run_in_transaction(steps, timeout_secs=180), tries

    def apart(self, buyer):
        """Look first. Then pay, and buy in a transaction that never looks again."""
        if self.look() <= 0:
            return False, 1
        time.sleep(THINKING)
        tries = 0

        def steps(t):
            nonlocal tries
            tries += 1
            self.sell(t, buyer)
        self.db.run_in_transaction(steps, timeout_secs=180)
        return True, tries

    def count(self):
        with self.db.snapshot(multi_use=True) as now:
            return list(now.execute_sql("SELECT COUNT(*) FROM sales"))[0][0], self.read(now)

    def close(self):
        pass


SHOPS = {"alloydb": (AlloyDB, ("together", "strict", "onestep")), "spanner": (Spanner, ("together", "apart"))}
