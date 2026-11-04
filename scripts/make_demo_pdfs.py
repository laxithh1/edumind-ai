"""PRESENTATION MOCK, demo-mock branch only: build full-page lecture PDFs for the demo.

Each page keeps the original one-line fact from tests/fixtures word for word, on the same
page number, surrounded by normal lecture text. tests/fixtures itself must stay as it is:
the project's tests depend on those exact one-line pages.

Run from the repo root:  python scripts/make_demo_pdfs.py
"""

import io
from pathlib import Path

import fitz

OUT_DIR = Path("sample_data") / "demo_pdfs"
PAGE = fitz.paper_rect("a4")
MARGIN = 68
CSS = """
* {font-family: sans-serif; font-size: 11.5pt; line-height: 1.55;}
h1 {font-size: 18pt; font-weight: bold; margin-bottom: 10pt;}
h2 {font-size: 13pt; font-weight: bold; margin-top: 10pt; margin-bottom: 4pt;}
p {margin-bottom: 8pt;}
li {margin-bottom: 3pt;}
pre {font-family: monospace; font-size: 10pt; line-height: 1.35; margin-bottom: 8pt;}
"""

SAMPLE_PAGES = [
    """<h1>Introduction to Databases</h1>
<p>Course: Database Systems 101. These notes follow the lectures in order and are the main reading for the course. Read each chapter before its lecture and try the review questions at the end of the chapter.</p>
<h2>Why this course matters</h2>
<p>Almost every modern application depends on stored data. A university records its students and grades, a shop records its products and orders, and a hospital records its patients and appointments. In each case the data must stay correct, must be available to many people at the same time, and must survive a power failure or a crashed program. This course explains the ideas and tools that make that possible.</p>
<h2>What you will learn</h2>
<ul>
<li>Chapter 1 explains what data and databases are, and what a database management system does.</li>
<li>Chapter 2 introduces the relational model, including tables, rows, columns and keys.</li>
<li>Chapter 3 teaches SQL, the language used to read and change relational data.</li>
<li>Chapter 4 covers normalization, which is how we design tables that stay clean.</li>
<li>Chapter 5 explains transactions, which keep data correct when things go wrong.</li>
</ul>
<h2>How the course is assessed</h2>
<p>The course has weekly lab exercises, a midterm exam and a final design project. In the project, you design a small database for a real organization, write the tables, and show how it answers useful questions. The labs build the skills needed for the project, so it is worth keeping up with them from the first week.</p>
<h2>Before you start</h2>
<p>You do not need earlier database experience. Basic programming knowledge helps, but the early chapters explain each idea from the beginning, and every new term is defined the first time it is used.</p>""",
    """<h1>Chapter 1: Data and Databases</h1>
<p>Data is a collection of recorded facts, such as a student's name, a product's price or the date of an exam. On its own, a single fact tells us little. It becomes useful when it is stored together with related facts in a way that lets us find and combine them later.</p>
<p>A database is an organized collection of data stored electronically.</p>
<p>The word organized is the important part. A folder of unrelated documents holds data, but it is hard to ask questions of it. In a database, the data follows a planned structure, so a question such as "which students are registered for this course?" can be answered quickly and reliably.</p>
<h2>Why not use ordinary files?</h2>
<p>Many early systems stored each program's data in its own files. This approach causes several problems as a system grows:</p>
<ul>
<li>The same fact is copied into many files, and the copies can start to disagree.</li>
<li>Each new question may need a new program to read the files.</li>
<li>Two people changing a file at the same moment can overwrite each other's work.</li>
<li>A crash in the middle of an update can leave a file half changed.</li>
<li>It is hard to give each user access to only the data they should see.</li>
</ul>
<h2>Examples around us</h2>
<p>A library catalogue records books, members and loans. A bank records accounts and every movement of money. A social network records people, their posts and who follows whom. These systems look very different to their users, yet all of them rely on the same basic ideas, which is why the skills in this course apply so widely.</p>
<p>A well-designed database also separates the data from the programs that use it. The website of a shop can change completely while the product data stays the same, and a new mobile application can use that same data on the first day it is released.</p>""",
    """<h1>Chapter 1 (continued)</h1>
<p>Users and application programs rarely touch a database's files directly. They work through a layer of software that takes care of storage, safety and sharing on their behalf.</p>
<p>A DBMS (Database Management System) is software that creates and manages databases.</p>
<p>Well-known examples include PostgreSQL, MySQL, SQLite, Oracle Database and Microsoft SQL Server. They differ in size and features, but they offer the same core services, so what you learn on one mostly transfers to the others.</p>
<h2>What a DBMS provides</h2>
<ul>
<li><b>Storage:</b> it decides how data is arranged on disk so it can be found quickly.</li>
<li><b>A query language:</b> users describe the data they want, and the system works out how to fetch it.</li>
<li><b>Concurrency control:</b> many users can work at once without damaging each other's changes.</li>
<li><b>Recovery:</b> after a crash, the system returns the data to a correct state.</li>
<li><b>Security:</b> accounts and permissions control who can read or change each part of the data.</li>
</ul>
<h2>People who work with databases</h2>
<p>Database administrators keep the system running, plan backups and manage access. Database designers decide which tables are needed and how they relate. Application developers write the programs that read and change the data. End users usually see only those programs and may never know that a database is behind them.</p>
<h2>Client and server</h2>
<p>Many systems run the DBMS as a server, and application programs connect to it over a network. This lets a website and a reporting tool share one set of data. Smaller systems such as SQLite instead run inside the application and keep the whole database in one file, which makes them a good choice for learning and for mobile applications.</p>""",
    """<h1>Chapter 2: The Relational Model</h1>
<p>Several ways of structuring data have been proposed over the years. The relational model, introduced by Edgar F. Codd in 1970, became the most widely used because it is simple to understand and is based on sound mathematics.</p>
<p>In the relational model, data is organized into tables made of rows and columns.</p>
<p>Each table describes one kind of thing, such as students or courses. Each column describes one property of that thing, such as a name or a date. Each row describes one particular student or course.</p>
<h2>A small example</h2>
<pre>
Student
student_id   name            department
1001         Sara Yilmaz     Computer Science
1002         Omar Haddad     Mathematics
1003         Elif Demir      Computer Science
</pre>
<p>This table has three columns and three rows. The order of the rows carries no meaning, so a query must say which rows it wants rather than asking for "the second row".</p>
<h2>Important terms</h2>
<ul>
<li>A <b>schema</b> describes the structure of a table: its name and its columns.</li>
<li>A <b>data type</b> limits what a column can hold, such as integers, text or dates.</li>
<li>A <b>NULL</b> marks a value that is missing or unknown. It is not the same as zero or empty text.</li>
<li>A <b>constraint</b> is a rule the DBMS enforces, such as "this column can't be empty".</li>
</ul>
<h2>Why tables work well</h2>
<p>Because everything is stored in the same simple form, one language can work with any table. Tables can also be combined using the values they share, so related facts can be stored separately and joined only when they are needed.</p>""",
    """<h1>Chapter 2 (continued)</h1>
<p>A table is only useful if we can refer to one particular row without any confusion. Names are not reliable for this, because two students can share a name, and a person's name can change. Tables therefore use keys.</p>
<p>A primary key uniquely identifies each row in a table.</p>
<p>In the Student table from the previous page, student_id is the primary key. No two rows can have the same value in that column, and the value can never be NULL. The DBMS checks both rules and refuses any change that would break them.</p>
<h2>Choosing a primary key</h2>
<ul>
<li>It should be unique now and stay unique in the future.</li>
<li>It should rarely, if ever, change once it has been assigned.</li>
<li>It should be short, because other tables will often store copies of it.</li>
<li>It should not hold private information, such as a national ID number.</li>
</ul>
<p>For these reasons, many designers add a generated number that has no other meaning. This is called a surrogate key. A key taken from the real world, such as an ISBN for a book, is called a natural key. Both are valid, and the right choice depends on how stable and private the real-world value is.</p>
<h2>Keys made of several columns</h2>
<p>Sometimes one column is not enough. In a table recording which student took which course, a student appears many times and so does a course. Only the pair of values identifies a row. A key like this is called a composite key.</p>
<pre>
CREATE TABLE Student (
    student_id  INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    department  TEXT
);
</pre>
<p>The statement above creates the table and tells the DBMS which column is the key.</p>""",
    """<h1>Chapter 2 (continued)</h1>
<p>Real data is spread over several tables. A student record is in one table and the courses are in another, so the database needs a way to connect them without copying everything.</p>
<p>A foreign key links a row in one table to a row in another table.</p>
<p>A foreign key is a column whose values must match the primary key of another table. Consider a table that records course registrations:</p>
<pre>
Registration
student_id   course_code   semester
1001         CS101         Fall
1001         MATH201       Fall
1003         CS101         Spring
</pre>
<p>Here student_id refers to a row of the Student table. The name, department and other details stay in one place, and each registration only stores the student's number.</p>
<h2>Referential integrity</h2>
<p>The DBMS uses foreign keys to protect the connections between tables. This protection is called referential integrity. It will refuse to add a registration for a student who does not exist. It also has to decide what happens when a student is deleted, and the designer can choose between these options:</p>
<ul>
<li><b>Restrict:</b> refuse the delete while registrations still exist.</li>
<li><b>Cascade:</b> delete the student's registrations as well.</li>
<li><b>Set NULL:</b> keep the row but clear the link.</li>
</ul>
<h2>Kinds of relationships</h2>
<p>In a one-to-many relationship, one department has many students, so the student table holds the foreign key. In a many-to-many relationship, students take many courses and courses have many students, so a separate table such as Registration holds a foreign key to each side.</p>""",
    """<h1>Chapter 3: SQL</h1>
<p>SQL, the Structured Query Language, is the standard language for working with relational databases. It was developed in the 1970s and is still used in nearly every relational DBMS today. It is a declarative language: you describe the result you want and the system decides how to produce it.</p>
<h2>Reading data</h2>
<p>The SELECT statement is used to read data from a table.</p>
<p>At its simplest, a query names the columns to return and the table to read them from. A WHERE clause keeps only the rows that match a condition, and ORDER BY sorts the result.</p>
<pre>
SELECT name, department
FROM Student
WHERE department = 'Computer Science'
ORDER BY name;
</pre>
<h2>Combining tables</h2>
<p>A join combines rows from two tables using the values they share. The following query lists each student with their registered courses, using the foreign key from the previous chapter.</p>
<pre>
SELECT s.name, r.course_code
FROM Student s
JOIN Registration r ON r.student_id = s.student_id;
</pre>
<h2>Summarizing data</h2>
<p>Aggregate functions such as COUNT, SUM, AVG, MIN and MAX compute one value from many rows. Combined with GROUP BY, they answer questions like "how many students are in each department?".</p>
<pre>
SELECT department, COUNT(*) AS students
FROM Student
GROUP BY department;
</pre>
<p>Practice is the fastest way to learn SQL. Try changing the conditions in these queries and predict the result before you run them.</p>""",
    """<h1>Chapter 3 (continued)</h1>
<p>Reading data does not change anything, but a database also has to keep up with the real world. New students enrol, details change and old records are removed. SQL has three main statements for these changes.</p>
<p>INSERT adds new rows, UPDATE changes existing rows, and DELETE removes rows.</p>
<h2>Examples</h2>
<pre>
INSERT INTO Student (student_id, name, department)
VALUES (1004, 'Ali Kaya', 'Physics');

UPDATE Student
SET department = 'Mathematics'
WHERE student_id = 1004;

DELETE FROM Student
WHERE student_id = 1004;
</pre>
<h2>Be careful with WHERE</h2>
<p>An UPDATE or DELETE without a WHERE clause applies to every row in the table. This is one of the most common and most expensive mistakes in SQL. A good habit is to run a SELECT with the same WHERE clause first, check which rows it returns, and only then run the change.</p>
<h2>The DBMS checks every change</h2>
<p>Each change must obey the table's constraints. An INSERT with a primary key that already exists is refused. An UPDATE that sets a required column to NULL is refused. A DELETE may be refused if a foreign key in another table still refers to the row. These checks stop mistakes from reaching the data.</p>
<h2>Protecting against unsafe input</h2>
<p>Programs often build statements from what users type. Joining that text straight into a statement allows SQL injection, where a user tricks the database into running commands of their own. Parameterized queries prevent this by sending the statement and the values separately, so typed text is never treated as a command.</p>""",
    """<h1>Chapter 4: Normalization</h1>
<p>A database can hold correct data and still be badly designed. Consider one large table that stores every registration together with the student's name, the student's department and the course title. It works at first, but the same facts are repeated in row after row.</p>
<p>Normalization is the process of reducing data redundancy.</p>
<p>Redundancy means storing the same fact more than once. It wastes space, but the larger danger is that the copies can stop agreeing with each other.</p>
<h2>Three common problems</h2>
<ul>
<li><b>Update anomaly:</b> a course title changes and must be fixed in hundreds of rows. If one row is missed, the data now contradicts itself.</li>
<li><b>Insertion anomaly:</b> a new course cannot be recorded until a student registers for it, because every row needs a student.</li>
<li><b>Deletion anomaly:</b> when the last student leaves a course, removing that row also loses the course title.</li>
</ul>
<h2>The basic idea</h2>
<p>Normalization splits a large table into smaller ones so that each fact is stored in exactly one place. The tables are then connected with foreign keys, and joins bring the facts back together whenever a query needs them.</p>
<pre>
Before: Registration(student_id, student_name, course_code, course_title)
After:  Student(student_id, student_name)
        Course(course_code, course_title)
        Registration(student_id, course_code)
</pre>
<p>The steps of this process are called normal forms. Each normal form sets a stricter rule than the one before it. The next page introduces the first of these rules, and most practical designs aim for at least third normal form.</p>""",
    """<h1>Chapter 4 (continued)</h1>
<p>The normal forms give designers a checklist. A table is tested against each rule in order, and it is split whenever it breaks one.</p>
<p>First normal form (1NF) requires that every column holds a single, atomic value.</p>
<p>A table that stores several phone numbers in one column breaks this rule. Searching and updating become difficult, because the DBMS sees one long piece of text and not separate numbers.</p>
<pre>
Not in 1NF:
student_id   phones
1001         555-0101, 555-0102

In 1NF:
student_id   phone
1001         555-0101
1001         555-0102
</pre>
<h2>Second and third normal form</h2>
<p>Second normal form (2NF) applies to tables with a composite key. Every other column must depend on the whole key, not only part of it. In a table keyed by student and course, a course title depends only on the course, so it belongs in the Course table.</p>
<p>Third normal form (3NF) goes one step further. Columns must depend directly on the key and not on another non-key column. If a Student table stores a department and also that department's building, the building depends on the department, so it belongs in a Department table.</p>
<h2>When to stop</h2>
<p>Normalized tables keep data consistent, but answering a question may require more joins. In systems that mostly read data, such as reporting tools, designers sometimes accept a little redundancy to make queries faster. This is called denormalization. It should be a deliberate choice, made after measuring a real performance problem, because the risks of redundancy return with it.</p>""",
    """<h1>Chapter 5: Transactions</h1>
<p>Many real tasks need several changes that belong together. Moving money between two bank accounts means subtracting from one and adding to the other. If the system crashes between those two steps, money has disappeared. A transaction groups such steps into one unit of work.</p>
<p>ACID stands for Atomicity, Consistency, Isolation and Durability.</p>
<p>These four properties describe what a reliable DBMS promises for every transaction.</p>
<ul>
<li><b>Atomicity:</b> all of the steps happen, or none of them do. After a failure, partial work is undone.</li>
<li><b>Consistency:</b> a transaction moves the database from one valid state to another, and all constraints still hold.</li>
<li><b>Isolation:</b> transactions running at the same time don't see each other's unfinished work.</li>
<li><b>Durability:</b> once a transaction is committed, its changes survive a crash or power failure.</li>
</ul>
<h2>Example</h2>
<pre>
BEGIN;
UPDATE Account SET balance = balance - 100 WHERE id = 1;
UPDATE Account SET balance = balance + 100 WHERE id = 2;
COMMIT;
</pre>
<p>COMMIT makes the changes permanent. If something goes wrong before that point, ROLLBACK cancels all of the changes as if the transaction never started.</p>
<h2>How the DBMS keeps these promises</h2>
<p>Most systems write each change to a log before applying it to the data. After a crash, the log shows which transactions finished and must be kept and which did not and must be undone. For isolation, the system uses locks or keeps several versions of each row, so readers and writers interfere with each other as little as possible.</p>""",
    """<h1>Summary</h1>
<p>This final page brings the main ideas of the course together. Use it as a checklist when you revise for the exam.</p>
<p>Databases store data, SQL reads and changes it, and normalization keeps it clean.</p>
<h2>Key ideas by chapter</h2>
<ul>
<li><b>Chapter 1:</b> a DBMS gives many users safe, shared access to stored data, which ordinary files cannot do on their own.</li>
<li><b>Chapter 2:</b> the relational model stores data in tables. Keys identify rows and connect tables to each other.</li>
<li><b>Chapter 3:</b> SQL describes the data you want. Always check your WHERE clause before changing or removing rows.</li>
<li><b>Chapter 4:</b> store each fact once. Normal forms give a clear method for finding and fixing redundancy.</li>
<li><b>Chapter 5:</b> transactions group related changes, so failures and simultaneous users don't damage the data.</li>
</ul>
<h2>Review questions</h2>
<ul>
<li>Why is a shared database safer than separate files for each program?</li>
<li>What makes a good primary key, and when would you use a composite key?</li>
<li>What is the difference between restricting and cascading a delete?</li>
<li>Write a query that counts the registered students in each course.</li>
<li>Give an example of an update anomaly, then redesign the tables to prevent it.</li>
<li>Which ACID property protects a committed transfer from a power failure?</li>
</ul>
<h2>Where to go next</h2>
<p>Later courses cover indexing and query optimization, distributed databases and non-relational systems. Each of these builds on the ideas in these notes. The best preparation is practical: design a small database of your own, fill it with data, and try to answer real questions with SQL.</p>""",
]

SECOND_PAGES = [
    """<h1>Introduction to Networks</h1>
<p>Course: Computer Networks 101. A computer network is a group of devices connected so that they can exchange data. These notes introduce how data finds its way from one device to another, and how applications rely on the network to deliver it correctly.</p>
<h2>Why networks matter</h2>
<p>Web browsing, email, video calls and online banking all depend on networks. Many of the applications we think of as running on a phone or laptop actually depend on servers elsewhere, so understanding networks helps explain why applications sometimes feel slow or stop working.</p>
<h2>Kinds of networks</h2>
<ul>
<li>A <b>local area network (LAN)</b> connects devices in one building, such as a home or an office.</li>
<li>A <b>wide area network (WAN)</b> connects sites across cities or countries.</li>
<li>The <b>Internet</b> is a worldwide network of networks that all follow shared rules.</li>
</ul>
<h2>Protocols and layers</h2>
<p>A protocol is an agreed set of rules for communication. Networks divide the work into layers, and each layer solves one problem and relies on the layer below it.</p>
<ul>
<li>The <b>link layer</b> moves data between devices on the same local network.</li>
<li>The <b>internet layer</b> moves data between networks, using IP addresses.</li>
<li>The <b>transport layer</b> moves data between applications, using protocols such as TCP.</li>
<li>The <b>application layer</b> holds protocols such as HTTP for the web and SMTP for email.</li>
</ul>
<h2>Packets</h2>
<p>Large messages are divided into small pieces called packets. Each packet travels on its own and may take a different path. This lets many users share the same links, and traffic can flow around a failed link. Because packets can be lost or delayed, higher layers must deal with those problems, as later pages explain.</p>""",
    """<h1>IP Addresses</h1>
<p>Before two devices can communicate across networks, each needs a way to refer to the other. The Internet Protocol (IP) provides this addressing system.</p>
<p>An IP address identifies a device on a network.</p>
<p>Every packet carries the address of its sender and its destination, much like the addresses on an envelope. Routers read the destination address and pass each packet one step closer to where it needs to go.</p>
<h2>IPv4 and IPv6</h2>
<p>An IPv4 address is 32 bits long and is usually written as four numbers, such as 192.168.1.20. This allows about 4.3 billion addresses, which is no longer enough for every device. IPv6 uses 128 bits, written in hexadecimal, and provides a vastly larger address space.</p>
<h2>Networks and subnets</h2>
<p>An address has two parts: one identifies the network and the other identifies the device on it. A subnet mask, or a suffix such as /24, shows where the split falls. In 192.168.1.20/24, the first 24 bits name the network, so devices from 192.168.1.1 to 192.168.1.254 can reach each other directly.</p>
<h2>Public and private addresses</h2>
<p>Private ranges such as 192.168.0.0/16 and 10.0.0.0/8 are used inside homes and organizations. A router using Network Address Translation (NAT) lets many private devices share one public address when they reach the Internet.</p>
<h2>Getting an address and finding a name</h2>
<ul>
<li><b>DHCP</b> gives a device an address automatically when it joins a network.</li>
<li><b>DNS</b> translates names such as example.com into IP addresses, so people don't have to remember numbers.</li>
</ul>
<p>An IP address gets a packet to the correct device, but it does not say which application should receive it. That is the job of the transport layer, covered on the next page.</p>""",
    """<h1>TCP</h1>
<p>The Internet Protocol makes a best effort to deliver packets, but it gives no guarantees. Packets can be lost, duplicated or arrive in the wrong order. Most applications need something more dependable, and the Transmission Control Protocol provides it.</p>
<p>TCP provides reliable, ordered delivery of data between applications.</p>
<p>Applications are identified by port numbers. A web server usually listens on port 443 for HTTPS, so one device can run many networked applications at the same time.</p>
<h2>Opening a connection</h2>
<p>TCP sets up a connection before sending data, using a three-way handshake:</p>
<ul>
<li>The client sends a SYN message to request a connection.</li>
<li>The server replies with a SYN-ACK message to accept it.</li>
<li>The client sends an ACK message, and data can begin to flow.</li>
</ul>
<h2>How TCP stays reliable</h2>
<p>Each byte of data has a sequence number. The receiver uses these numbers to put data back in order and to detect gaps, and it sends acknowledgements for what has arrived. If an acknowledgement doesn't come back in time, the sender transmits the data again.</p>
<h2>Sharing the network fairly</h2>
<p>Flow control stops a fast sender from overwhelming a slow receiver. Congestion control reduces the sending rate when the network appears to be overloaded, which helps many connections share the same links.</p>
<h2>TCP compared with UDP</h2>
<p>UDP is a simpler transport protocol. It has no connection, no acknowledgements and no ordering, so it adds very little delay. Video calls and online games often use it because late data is no longer useful. Web pages, email and file transfers use TCP, because every byte has to arrive correctly.</p>""",
]


def _write_pdf(path: Path, pages: list[str], course: str) -> None:
    """Lay out one full page per entry, add page numbers, and save the file."""
    frame = PAGE + (MARGIN, MARGIN - 8, -MARGIN, -MARGIN)
    with fitz.open() as doc:
        for number, html in enumerate(pages, start=1):
            story = fitz.Story(html=html, user_css=CSS)
            memory = io.BytesIO()
            writer = fitz.DocumentWriter(memory)
            more, filled = story.place(frame)
            if more:
                raise SystemExit(f"{path.name} page {number} doesn't fit: shorten its text")
            device = writer.begin_page(PAGE)
            story.draw(device)
            writer.end_page()
            writer.close()
            with fitz.open(stream=memory.getvalue(), filetype="pdf") as one_page:
                doc.insert_pdf(one_page)
            used = (filled[3] - frame.y0) / frame.height
            print(f"{path.name} page {number}: {used:.0%} full")
            footer = f"{course}  |  Page {number} of {len(pages)}"
            doc[-1].insert_text((MARGIN, PAGE.height - 34), footer, fontsize=9, color=(0.4, 0.4, 0.4))
        doc.save(path, garbage=4, deflate=True)


def main() -> None:
    """Build both demo PDFs."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _write_pdf(OUT_DIR / "sample.pdf", SAMPLE_PAGES, "Database Systems 101")
    _write_pdf(OUT_DIR / "second.pdf", SECOND_PAGES, "Computer Networks 101")


if __name__ == "__main__":
    main()
