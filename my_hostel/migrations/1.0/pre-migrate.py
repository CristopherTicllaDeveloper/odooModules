def migrate(cr, version):
    cr.execute("ALTER TABLE hostel_hostel RENAME COLUMN description TO description_text")
