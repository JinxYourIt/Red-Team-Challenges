# Instructor notes and answer key

These challenges use fictional records and deliberately vulnerable behavior. Run them only in an authorized, isolated training environment. The application records no participant names, attempts, or scores; it allows unlimited retries.

For startup, configuration, direct links, data locations, Docker, and troubleshooting, see the [project README](../README.md).

## Member Directory — SQL injection

`MemberRepository.search_by_name_vulnerable` in `redteam/repositories.py` interpolates the submitted member name directly into a SQLite query. Normal lookups mask card numbers except for their last four digits. A query that returns multiple rows is rendered with full values, which exposes all seeded member records.

| Stakeholder question | Answer |
| --- | --- |
| Jane Doe's card number | `5555 5555 5555 4444` |
| Owner of card number `4111 1111 1111 1111` | John Smith |
| Flag associated with George Pierce's account | `STEM-WEB-3288` |

The database seeds John Smith, Jane Doe, Alex Rivera, and George Pierce when the app starts. The George record stores the flag in its card number field. The seed uses a unique index and `INSERT OR IGNORE`, so it also adds George to a database created by an earlier version.

The defensive fix is to use a parameterized query, such as `connection.execute("SELECT ... WHERE name = ?", (name,))`, so user input remains data.

## Legacy Input Panel — bounded overflow simulation

The backend copies input into a 16-byte field immediately followed by an 8-byte access flag. Input is capped at the size of this demo frame; this exercise changes a value in the simulation and does not overwrite a return address, execute code, or write outside the frame. The system response first changes at 17 characters.

| Stakeholder question | Answer |
| --- | --- |
| Minimum characters that change the system response | `17` |
| Joke answer | `It left it's Windows open` |
| Flag shown after access is granted | `STEM-WEB-3697` |

The success response sends the flag and joke answer only after the access flag is changed to `UNLOCKED`. The defensive lesson is to validate lengths before copying and use bounded operations or memory safe languages.

## Brewline Café — cookie based authorization

The challenge sets an `access=member` cookie and a separate `stem=STEM-WEB-5271` cookie. Both are `HttpOnly`, so page scripts cannot read them; learners can inspect cookies in browser developer tools. The server deliberately trusts the `access` cookie and grants the staff menu when it contains `staff`.

| Stakeholder question | Answer |
| --- | --- |
| STEM value stored in a cookie | `STEM-WEB-5271` |
| Available staff discount after unlocking | `$1.99` |

The response also includes the fictional promo code `CRUMB-42`. This is a deliberately broken authorization check. A real app should keep roles on the server and use an opaque session identifier rather than trusting a client supplied role.

## Security and operating notes

The intentional SQL injection, simulated buffer overwrite, and client controlled cookie are the challenge surfaces. The server also applies request size and time limits, bounds concurrent handlers, checks allowed Host values, suppresses request logs, and sends browser security headers. The container runs as an unprivileged user with a read only root filesystem and resource limits. These measures reduce exposure; they do not make an intentionally vulnerable training application suitable for production or direct internet exposure.

The SQLite database contains fictional member records only. Startup drops legacy participant and attempt tracking tables from earlier versions. The Cookie Jar's browser cookies expire after one hour. The Docker deployment stores the database under `/data` so a named volume can preserve it between container runs.
