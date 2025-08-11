def migrate(cr, version):
    cr.execute("SELECT id, description_text FROM hostel_hostel")
    for record_id, old_value in cr.fetchall():
        if old_value:
            new_value = old_value[:255]
            cr.execute("UPDATE hostel_hostel SET description=%s WHERE id=%s", (new_value, record_id))
