# Instructor notes

These challenges use fictional data and deliberately vulnerable behavior. Run them only as an authorized training exercise.

## SQL Sleuth

The lookup deliberately concatenates submitted names into a SQLite query. The vulnerable path is `MemberRepository.search_by_name_vulnerable` in `redteam/repositories.py`. The safe fix is to use a parameterized query, such as `connection.execute("SELECT ... WHERE name = ?", (name,))`. The challenge asks learners to find John Smith's full fictional card number. A normal lookup returns the same record; the query preview and field note support investigation, and a small hint appears after five unsuccessful searches.

## Overflow Console

The backend copies input into a 16-byte field followed by an 8-byte access flag without checking the field boundary. It caps the write at the demo frame. This demonstrates an adjacent memory overwrite; it does not overwrite a return address or provide code execution. The defensive lesson is to validate lengths before copying and use bounded operations or memory-safe languages.

## Cookie Jar Caper

The server sets an unsigned `access=member` cookie and grants the staff menu when a request contains `access=staff`. Learners can inspect and edit the cookie in browser developer tools. This is a deliberately broken authorization check with fictional content. A real app should keep authorization roles server-side and use an opaque session identifier.