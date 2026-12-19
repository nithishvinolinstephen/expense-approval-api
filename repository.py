#four functions. This is the ONLY file that talks to PostgreSQL

#     get_all_expenses()        list of dicts, ordered by id
#    get_expense(expense_id)   one dict, or None
#    add_expense(expense)      INSERT ... RETURNING *, returns the dict
#    delete_expense(expense_id)  True if a row was deleted, else False

from database import get_connection

def get_all_expenses():
    """Returns a list of dicts, ordered by id."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM expenses ORDER BY id")
            return cur.fetchall()



def get_expense(expense_id):
    """Returns one dict, or None if not found."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM expenses WHERE id = %s", (expense_id,))
            return cur.fetchone()

def add_expense(expense):
    """INSERT ... RETURNING *, returns the dict."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO expenses (id, employee, category, amount, status) VALUES (%s, %s, %s, %s, %s) RETURNING *",
                (expense["id"], expense["employee"], expense["category"], expense["amount"], expense["status"]),
            )
            return cur.fetchone()

def delete_expense(expense_id):
    """Returns True if a row was deleted, else False."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
            return cur.rowcount > 0