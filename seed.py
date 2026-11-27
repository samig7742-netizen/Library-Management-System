"""
Comprehensive Database Seeder for Professional Library Management System
Seeds all initial entities across all 53 tables with realistic, meaningful academic data.
Developer: Muhammad Sami
Course: Web Engineering (CSE601330)
"""

import sys
from datetime import datetime, date, timedelta, time
from app import create_app
from app.extensions import db
from app.models import *

app = create_app('development')


def seed_database():
    with app.app_context():
        print("Dropping existing tables and rebuilding schema...")
        db.drop_all()
        db.create_all()
        print("Database schema verified (53 tables created).")

        # ---------------------------------------------------------
        # 1. System Settings
        # ---------------------------------------------------------
        print("Seeding System Settings...")
        settings_data = [
            ('library_name', 'Apex Central University Library', 'string', 'general', 'Official name of the university library system'),
            ('fine_rate_per_day', '1.50', 'float', 'fines', 'Daily overdue charge rate in USD ($) per item'),
            ('default_loan_days', '14', 'integer', 'loans', 'Default borrowing duration in days'),
            ('default_max_books', '5', 'integer', 'loans', 'Default simultaneous book circulation limit'),
            ('contact_email', 'library@apex.edu', 'string', 'general', 'Primary administrative support email'),
            ('allow_partial_fines', 'true', 'boolean', 'fines', 'Whether patrons can pay fines in partial installments'),
            ('reservation_hold_days', '7', 'integer', 'loans', 'Days a fulfilled reserved copy is held at circulation desk')
        ]
        for key, val, stype, cat, desc in settings_data:
            db.session.add(SystemSetting(
                setting_key=key, setting_value=val, setting_type=stype,
                category=cat, description=desc, is_public=True
            ))

        # ---------------------------------------------------------
        # 2. Roles & Permissions
        # ---------------------------------------------------------
        print("Seeding Roles & Permissions...")
        roles = {
            'Super Admin': Role(name='Super Admin', code='super_admin', description='Full root access across all branches and modules', is_system=True),
            'Admin': Role(name='Admin', code='admin', description='Library branch supervisor and operations manager', is_system=True),
            'Librarian': Role(name='Librarian', code='librarian', description='Circulation desk officer and catalog manager', is_system=True),
            'Student': Role(name='Student', code='student', description='Enrolled university student patron', is_system=True),
            'Faculty Member': Role(name='Faculty Member', code='faculty', description='University teaching and research faculty member', is_system=True)
        }
        for r in roles.values():
            db.session.add(r)
        db.session.flush()

        # Core permissions
        perms_data = [
            ('Catalog View', 'books.view', 'books', 'Browse catalog and view title details'),
            ('Catalog Create', 'books.create', 'books', 'Add new titles to catalog'),
            ('Catalog Edit', 'books.edit', 'books', 'Update catalog metadata'),
            ('Catalog Delete', 'books.delete', 'books', 'Remove titles from catalog'),
            ('Circulation Issue', 'loans.issue', 'loans', 'Check out copies to patrons'),
            ('Circulation Return', 'loans.return', 'loans', 'Receive returned books and assess condition'),
            ('Fine Collect', 'fines.collect', 'fines', 'Collect fine payments and issue receipts'),
            ('Reports Access', 'reports.view', 'reports', 'Access executive circulation and financial analytics'),
            ('Admin Settings', 'admin.manage', 'admin', 'Manage system settings and audit trail')
        ]
        for name, code, mod, desc in perms_data:
            p = Permission(name=name, code=code, module=mod, description=desc)
            db.session.add(p)
            db.session.flush()
            # Super admin and Admin have all permissions
            roles['Super Admin'].permissions.append(p)
            roles['Admin'].permissions.append(p)
            if mod in ['books', 'loans', 'fines']:
                roles['Librarian'].permissions.append(p)
            if code == 'books.view':
                roles['Student'].permissions.append(p)
                roles['Faculty Member'].permissions.append(p)

        # ---------------------------------------------------------
        # 3. Branches, Departments, Opening Hours, Holidays
        # ---------------------------------------------------------
        print("Seeding Branches and Organization...")
        b_main = Branch(name='Main Campus Library', code='MAIN', address='Academic Block A, Central Campus', phone='+1-555-0101', email='main.library@apex.edu')
        b_eng = Branch(name='Engineering & Tech Library', code='ENG', address='Technology Complex Level 2', phone='+1-555-0102', email='eng.library@apex.edu')
        b_med = Branch(name='Health Sciences Library', code='MED', address='Medical Hall Block C', phone='+1-555-0103', email='med.library@apex.edu')
        db.session.add_all([b_main, b_eng, b_med])
        db.session.flush()

        for b in [b_main, b_eng, b_med]:
            for day in range(7):
                db.session.add(OpeningHour(
                    branch_id=b.id, day_of_week=day,
                    open_time=time(8, 0) if day < 6 else time(10, 0),
                    close_time=time(21, 0) if day < 5 else time(17, 0),
                    is_closed=(day == 6 and b.code != 'MAIN')
                ))
            db.session.add(Holiday(
                branch_id=b.id, name='New Year Day',
                holiday_date=date(2026, 1, 1), is_recurring=True,
                description='Official University Closure'
            ))
            db.session.add(Holiday(
                branch_id=b.id, name='Independence Day',
                holiday_date=date(2026, 8, 14), is_recurring=True,
                description='National Holiday'
            ))

        d_cs = Department(branch_id=b_eng.id, name='Computer Science & Software Engineering', code='CS', description='Computing sciences and software labs')
        d_ee = Department(branch_id=b_eng.id, name='Electrical Engineering', code='EE', description='Electronics and telecommunication')
        d_math = Department(branch_id=b_main.id, name='Mathematics & Statistics', code='MATH', description='Applied mathematics and modeling')
        d_biz = Department(branch_id=b_main.id, name='Business & Economics', code='MGMT', description='Management sciences')
        db.session.add_all([d_cs, d_ee, d_math, d_biz])
        db.session.flush()

        # ---------------------------------------------------------
        # 4. Shelves & Shelf Locations
        # ---------------------------------------------------------
        print("Seeding Shelves & Locations...")
        sh1 = Shelf(branch_id=b_eng.id, department_id=d_cs.id, shelf_code='SH-CS-01', floor_number=1, aisle='A1', capacity=80)
        sh2 = Shelf(branch_id=b_eng.id, department_id=d_cs.id, shelf_code='SH-CS-02', floor_number=1, aisle='A2', capacity=80)
        sh3 = Shelf(branch_id=b_main.id, department_id=d_math.id, shelf_code='SH-MATH-01', floor_number=2, aisle='B1', capacity=100)
        sh4 = Shelf(branch_id=b_main.id, department_id=d_biz.id, shelf_code='SH-MGMT-01', floor_number=2, aisle='C1', capacity=90)
        db.session.add_all([sh1, sh2, sh3, sh4])
        db.session.flush()

        shelf_locs = []
        for s in [sh1, sh2, sh3, sh4]:
            for tier in range(1, 4):
                loc = ShelfLocation(shelf_id=s.id, section='A', tier=tier, position_code=f"{s.shelf_code}-A-T{tier}", is_occupied=True)
                db.session.add(loc)
                shelf_locs.append(loc)
        db.session.flush()

        # ---------------------------------------------------------
        # 5. Categories & Subcategories
        # ---------------------------------------------------------
        print("Seeding Categories & Subcategories...")
        cat_cs = Category(name='Computer Science', code='CS', description='Computing, algorithms, programming, and AI', icon='fa-laptop-code', is_active=True)
        cat_math = Category(name='Mathematics', code='MATH', description='Calculus, discrete mathematics, and algebra', icon='fa-square-root-variable', is_active=True)
        cat_eng = Category(name='Engineering', code='ENG', description='Electrical, electronics, and robotics', icon='fa-gears', is_active=True)
        cat_biz = Category(name='Business & Finance', code='BIZ', description='Management, marketing, and entrepreneurship', icon='fa-chart-line', is_active=True)
        cat_lit = Category(name='Literature & Arts', code='LIT', description='Novels, classics, and philosophy', icon='fa-book-open', is_active=True)
        db.session.add_all([cat_cs, cat_math, cat_eng, cat_biz, cat_lit])
        db.session.flush()

        sub_se = Subcategory(category_id=cat_cs.id, name='Software Engineering & Architecture', code='CS-SE', description='Design patterns and practices')
        sub_ai = Subcategory(category_id=cat_cs.id, name='Artificial Intelligence & Data Science', code='CS-AI', description='Machine learning and neural networks')
        sub_algo = Subcategory(category_id=cat_cs.id, name='Algorithms & Data Structures', code='CS-ALGO', description='Computational complexity and algorithms')
        sub_calc = Subcategory(category_id=cat_math.id, name='Calculus & Analysis', code='MATH-CALC', description='Differential and integral calculus')
        sub_stats = Subcategory(category_id=cat_math.id, name='Probability & Statistics', code='MATH-STAT', description='Inferential statistics and data modeling')
        db.session.add_all([sub_se, sub_ai, sub_algo, sub_calc, sub_stats])
        db.session.flush()

        # ---------------------------------------------------------
        # 6. Languages, Publishers, Authors, Tags
        # ---------------------------------------------------------
        print("Seeding Languages, Authors & Publishers...")
        lang_en = Language(name='English', code='en')
        lang_ur = Language(name='Urdu', code='ur')
        lang_fr = Language(name='French', code='fr')
        lang_ar = Language(name='Arabic', code='ar')
        db.session.add_all([lang_en, lang_ur, lang_fr, lang_ar])
        db.session.flush()

        pub_pearson = Publisher(name='Pearson Education', address='221 River Street, Hoboken, NJ', email='info@pearson.com', country='United States')
        pub_oreilly = Publisher(name='O\'Reilly Media', address='1005 Gravenstein Hwy N, Sebastopol, CA', email='order@oreilly.com', country='United States')
        pub_mit = Publisher(name='MIT Press', address='One Rogers Street, Cambridge, MA', email='orders@mitpress.edu', country='United States')
        pub_aw = Publisher(name='Addison-Wesley Professional', address='75 Arlington Street, Boston, MA', email='contact@awprofessional.com', country='United States')
        pub_mcgraw = Publisher(name='McGraw-Hill Education', address='1325 Avenue of the Americas, New York, NY', email='support@mheducation.com', country='United States')
        db.session.add_all([pub_pearson, pub_oreilly, pub_mit, pub_aw, pub_mcgraw])
        db.session.flush()

        authors_dict = {
            'rcm': Author(name='Robert C. Martin', biography='Software engineer, co-author of Agile Manifesto, known as Uncle Bob.', nationality='American', birth_year=1952),
            'clrs': Author(name='Thomas H. Cormen', biography='Professor Emeritus of Computer Science at Dartmouth College.', nationality='American', birth_year=1956),
            'russell': Author(name='Stuart Russell', biography='Professor of Computer Science at University of California, Berkeley.', nationality='British', birth_year=1962),
            'norvig': Author(name='Peter Norvig', biography='Director of Research at Google and author of leading AI texts.', nationality='American', birth_year=1956),
            'kleppmann': Author(name='Martin Kleppmann', biography='Researcher in distributed systems and security at University of Cambridge.', nationality='German', birth_year=1983),
            'evans': Author(name='Eric Evans', biography='Thought leader in domain-driven design and software modeling.', nationality='American', birth_year=1960),
            'fowler': Author(name='Martin Fowler', biography='Chief Scientist at ThoughtWorks, author of Refactoring and Patterns of EAA.', nationality='British', birth_year=1963),
            'knuth': Author(name='Donald E. Knuth', biography='Father of the analysis of algorithms and author of The Art of Computer Programming.', nationality='American', birth_year=1938)
        }
        for a in authors_dict.values():
            db.session.add(a)
        db.session.flush()

        tags_data = ['algorithms', 'clean-code', 'artificial-intelligence', 'machine-learning', 'databases', 'system-design', 'refactoring', 'software-architecture']
        tags_dict = {}
        for t in tags_data:
            tag = Tag(name=t.replace('-', ' ').title(), slug=t)
            db.session.add(tag)
            tags_dict[t] = tag
        db.session.flush()

        # ---------------------------------------------------------
        # 7. Books, BookAuthors, BookCategories, BookTags, BookCopies, BookEditions
        # ---------------------------------------------------------
        print("Seeding Catalog Books and Physical Copies...")
        books_data = [
            {
                'title': 'Clean Code: A Handbook of Agile Software Craftsmanship',
                'subtitle': 'Craftsmanship in Software Engineering',
                'isbn10': '0132350882', 'isbn13': '9780132350884',
                'pub': pub_pearson, 'lang': lang_en, 'year': 2008, 'ed': 1, 'pages': 464, 'price': 42.99,
                'desc': 'Even bad code can function. But if code isn\'t clean, it can bring a development organization to its knees. Every year, countless hours and significant resources are lost because of poorly written code. But it doesn\'t have to be that way.',
                'authors': [authors_dict['rcm']], 'cats': [cat_cs], 'tags': ['clean-code', 'software-architecture']
            },
            {
                'title': 'Introduction to Algorithms',
                'subtitle': 'Fourth Edition (CLRS)',
                'isbn10': '026204630X', 'isbn13': '9780262046305',
                'pub': pub_mit, 'lang': lang_en, 'year': 2022, 'ed': 4, 'pages': 1312, 'price': 89.50,
                'desc': 'A comprehensive update of the leading algorithms text, with new material on matchings in bipartite graphs, online algorithms, machine learning, and other topics.',
                'authors': [authors_dict['clrs']], 'cats': [cat_cs, cat_math], 'tags': ['algorithms']
            },
            {
                'title': 'Artificial Intelligence: A Modern Approach',
                'subtitle': 'Fourth Global Edition',
                'isbn10': '0134610997', 'isbn13': '9780134610993',
                'pub': pub_pearson, 'lang': lang_en, 'year': 2020, 'ed': 4, 'pages': 1152, 'price': 95.00,
                'desc': 'The authoritative, most widely used and comprehensive introduction to the theory and practice of artificial intelligence.',
                'authors': [authors_dict['russell'], authors_dict['norvig']], 'cats': [cat_cs], 'tags': ['artificial-intelligence', 'machine-learning']
            },
            {
                'title': 'Designing Data-Intensive Applications',
                'subtitle': 'The Big Ideas Behind Reliable, Scalable, and Maintainable Systems',
                'isbn10': '1449373321', 'isbn13': '9781449373320',
                'pub': pub_oreilly, 'lang': lang_en, 'year': 2017, 'ed': 1, 'pages': 616, 'price': 54.99,
                'desc': 'Data is at the center of many challenges in system design today. Difficult issues need to be figured out, such as scalability, consistency, reliability, efficiency, and maintainability.',
                'authors': [authors_dict['kleppmann']], 'cats': [cat_cs], 'tags': ['databases', 'system-design']
            },
            {
                'title': 'Refactoring: Improving the Design of Existing Code',
                'subtitle': 'Second Edition',
                'isbn10': '0134757599', 'isbn13': '9780134757599',
                'pub': pub_aw, 'lang': lang_en, 'year': 2018, 'ed': 2, 'pages': 448, 'price': 49.99,
                'desc': 'For more than twenty years, serious programmers have relied on Martin Fowler\'s Refactoring to improve the design of existing code and enhance software maintainability.',
                'authors': [authors_dict['fowler']], 'cats': [cat_cs], 'tags': ['refactoring', 'clean-code']
            },
            {
                'title': 'Domain-Driven Design: Tackling Complexity in the Heart of Software',
                'subtitle': 'Enterprise Software Principles',
                'isbn10': '0321125215', 'isbn13': '9780321125217',
                'pub': pub_aw, 'lang': lang_en, 'year': 2003, 'ed': 1, 'pages': 560, 'price': 58.00,
                'desc': 'This is not a book about specific technologies. It offers readers a systematic approach to domain-driven design, presenting an extensive set of modeling practices.',
                'authors': [authors_dict['evans']], 'cats': [cat_cs], 'tags': ['software-architecture', 'system-design']
            },
            {
                'title': 'The Art of Computer Programming, Volume 1: Fundamental Algorithms',
                'subtitle': 'Third Edition',
                'isbn10': '0201896834', 'isbn13': '9780201896831',
                'pub': pub_aw, 'lang': lang_en, 'year': 1997, 'ed': 3, 'pages': 672, 'price': 69.99,
                'desc': 'The bible of all fundamental algorithms and the work that established computer science as a mathematically rigorous discipline.',
                'authors': [authors_dict['knuth']], 'cats': [cat_cs, cat_math], 'tags': ['algorithms']
            }
        ]

        created_books = []
        copy_barcode_counter = 1000
        for bmeta in books_data:
            book = Book(
                title=bmeta['title'],
                subtitle=bmeta['subtitle'],
                isbn10=bmeta['isbn10'],
                isbn13=bmeta['isbn13'],
                publisher_id=bmeta['pub'].id,
                language_id=bmeta['lang'].id,
                publication_year=bmeta['year'],
                edition_number=bmeta['ed'],
                total_pages=bmeta['pages'],
                price=bmeta['price'],
                is_reference_only=False,
                description=bmeta['desc'],
                is_active=True
            )
            db.session.add(book)
            db.session.flush()
            created_books.append(book)

            # Authors
            for idx, a in enumerate(bmeta['authors']):
                db.session.add(BookAuthor(
                    book_id=book.id, author_id=a.id,
                    role='Primary Author' if idx == 0 else 'Co-Author',
                    display_order=idx + 1
                ))
            # Categories
            for idx, c in enumerate(bmeta['cats']):
                db.session.add(BookCategory(
                    book_id=book.id, category_id=c.id, is_primary=(idx == 0)
                ))
            # Tags
            for tslug in bmeta['tags']:
                tag_obj = tags_dict.get(tslug)
                if tag_obj:
                    db.session.add(BookTag(book_id=book.id, tag_id=tag_obj.id))

            # Edition record
            db.session.add(BookEdition(
                book_id=book.id,
                edition_name=f"{book.edition_number}th Edition",
                isbn13=book.isbn13,
                format='Paperback',
                pages=book.total_pages
            ))

            # Book Image
            db.session.add(BookImage(
                book_id=book.id,
                image_url=f"/static/images/books/{book.isbn13}.jpg",
                caption=f"{book.title} front cover",
                is_cover=True
            ))

            # Physical copies (3 copies per title)
            for c_idx in range(1, 4):
                copy_barcode_counter += 1
                loc = shelf_locs[c_idx % len(shelf_locs)]
                copy = BookCopy(
                    book_id=book.id,
                    branch_id=b_eng.id if c_idx < 3 else b_main.id,
                    shelf_location_id=loc.id,
                    barcode=f"BC-{copy_barcode_counter}",
                    copy_number=c_idx,
                    status='available',
                    condition='Good',
                    price=book.price,
                    acquisition_date=date(2025, 1, 10)
                )
                db.session.add(copy)

        db.session.flush()

        # ---------------------------------------------------------
        # 8. Membership Plans & Payment Methods
        # ---------------------------------------------------------
        print("Seeding Membership Plans & Payment Methods...")
        plan_std = MembershipPlan(
            name='Student Standard', code='STUDENT_STD', duration_days=365,
            max_books_allowed=5, loan_duration_days=14, max_reserve_limit=3,
            fee=15.00, renewal_fee=10.00, description='Standard plan for undergraduates', is_active=True
        )
        plan_scholar = MembershipPlan(
            name='Graduate Scholar', code='STUDENT_SCHOLAR', duration_days=365,
            max_books_allowed=8, loan_duration_days=21, max_reserve_limit=5,
            fee=25.00, renewal_fee=20.00, description='Extended privileges for Masters and PhD candidates', is_active=True
        )
        plan_fac = MembershipPlan(
            name='Faculty Research', code='FACULTY_RES', duration_days=365,
            max_books_allowed=15, loan_duration_days=45, max_reserve_limit=10,
            fee=0.00, renewal_fee=0.00, description='Full access university faculty borrowing privilege', is_active=True
        )
        db.session.add_all([plan_std, plan_scholar, plan_fac])
        db.session.flush()

        pm_cash = PaymentMethod(name='Cash at Circulation Desk', code='cash', description='Physical cash currency payment', is_active=True)
        pm_card = PaymentMethod(name='Credit / Debit Card', code='card', description='Visa, MasterCard or POS terminal', is_active=True)
        pm_online = PaymentMethod(name='University Campus Portal', code='online', description='Student online ledger account', is_active=True)
        db.session.add_all([pm_cash, pm_card, pm_online])
        db.session.flush()

        # ---------------------------------------------------------
        # 9. System Users & User Profiles
        # ---------------------------------------------------------
        print("Seeding Users & Profiles...")
        users_meta = [
            ('superadmin', 'superadmin@apex.edu', 'Admin@123', 'Super Admin', 'Muhammad', 'Sami', 'Director of Libraries', 'CS-FAC-01'),
            ('admin', 'admin@apex.edu', 'Admin@123', 'Admin', 'Kashif', 'Rehman', 'Head Librarian', 'LIB-ADM-01'),
            ('librarian', 'librarian@apex.edu', 'Lib@123', 'Librarian', 'Fatima', 'Zahra', 'Circulation Officer', 'LIB-STF-02'),
            ('sami', 'sami@student.apex.edu', 'Student@123', 'Student', 'Muhammad', 'Sami', 'Computer Science Undergraduate', 'CS-2024-001'),
            ('alice', 'alice@student.apex.edu', 'Student@123', 'Student', 'Alice', 'Chen', 'Software Engineering Senior', 'SE-2023-042'),
            ('bob', 'bob@student.apex.edu', 'Student@123', 'Student', 'Robert', 'Miller', 'Data Science Junior', 'DS-2024-019'),
            ('dr_johnson', 'johnson@faculty.apex.edu', 'Faculty@123', 'Faculty Member', 'David', 'Johnson', 'Professor of Computer Science', 'FAC-CS-108')
        ]

        created_users = {}
        for username, email, pwd, role_name, fname, lname, dept_bio, std_id in users_meta:
            u = User(username=username, email=email, is_active=True, is_verified=True)
            u.set_password(pwd)
            u.roles.append(roles[role_name])
            db.session.add(u)
            db.session.flush()
            created_users[username] = u

            prof = UserProfile(
                user_id=u.id, first_name=fname, last_name=lname,
                phone='+92-300-1234567' if 'sami' in username else '+1-555-0199',
                address='University Campus Hostel Block B', city='Karachi',
                country='Pakistan' if 'sami' in username else 'United States',
                student_faculty_id=std_id, department=dept_bio,
                bio=f"{fname} {lname} - Registered {role_name} at Apex University Library."
            )
            db.session.add(prof)

            # Notification preferences
            db.session.add(NotificationPreference(
                user_id=u.id, email_notifications=True, in_app_notifications=True,
                due_date_reminder=True, overdue_alert=True, reservation_alert=True
            ))

        db.session.flush()

        # ---------------------------------------------------------
        # 10. Memberships & Membership Payments
        # ---------------------------------------------------------
        print("Seeding Memberships & Subscriptions...")
        mem_sami = Membership(
            user_id=created_users['sami'].id, plan_id=plan_scholar.id,
            membership_number='CARD-2026-SAMI01', start_date=date(2026, 1, 1),
            end_date=date(2027, 1, 1), status='active', notes='Graduate scholar scholarship card'
        )
        mem_alice = Membership(
            user_id=created_users['alice'].id, plan_id=plan_std.id,
            membership_number='CARD-2026-ALICE02', start_date=date(2026, 1, 1),
            end_date=date(2027, 1, 1), status='active'
        )
        mem_bob = Membership(
            user_id=created_users['bob'].id, plan_id=plan_std.id,
            membership_number='CARD-2026-BOB03', start_date=date(2026, 1, 1),
            end_date=date(2027, 1, 1), status='active'
        )
        mem_fac = Membership(
            user_id=created_users['dr_johnson'].id, plan_id=plan_fac.id,
            membership_number='CARD-2026-FAC108', start_date=date(2026, 1, 1),
            end_date=date(2027, 1, 1), status='active'
        )
        db.session.add_all([mem_sami, mem_alice, mem_bob, mem_fac])
        db.session.flush()

        # Membership payments
        db.session.add(MembershipPayment(
            membership_id=mem_sami.id, user_id=created_users['sami'].id,
            payment_method_id=pm_online.id, amount=25.00,
            receipt_number='RCP-MEM-2026-001', payment_status='paid',
            transaction_reference='TXN-CAMPUS-90142'
        ))
        db.session.add(MembershipPayment(
            membership_id=mem_alice.id, user_id=created_users['alice'].id,
            payment_method_id=pm_card.id, amount=15.00,
            receipt_number='RCP-MEM-2026-002', payment_status='paid',
            transaction_reference='TXN-VISA-44219'
        ))
        db.session.flush()

        # ---------------------------------------------------------
        # 11. Loans, LoanItems, ReturnRecords, Fines, FinePayments, Invoices
        # ---------------------------------------------------------
        print("Seeding Circulation Loans, Returns & Fines...")
        copies_list = BookCopy.query.all()

        # Loan 1: Active Loan for Sami (Clean Code)
        loan1 = Loan(
            user_id=created_users['sami'].id, membership_id=mem_sami.id,
            branch_id=b_eng.id, issued_by_id=created_users['librarian'].id,
            loan_number='LN-202611-0001', issue_date=datetime.utcnow() - timedelta(days=3),
            due_date=date.today() + timedelta(days=11), status='active', total_items=1
        )
        db.session.add(loan1)
        db.session.flush()
        c1 = copies_list[0]
        c1.status = 'loaned'
        db.session.add(LoanItem(loan_id=loan1.id, book_copy_id=c1.id, due_date=loan1.due_date, status='active'))

        # Loan 2: Overdue Loan for Bob (CLRS Algorithms - 5 days overdue)
        loan2 = Loan(
            user_id=created_users['bob'].id, membership_id=mem_bob.id,
            branch_id=b_eng.id, issued_by_id=created_users['librarian'].id,
            loan_number='LN-202610-0002', issue_date=datetime.utcnow() - timedelta(days=19),
            due_date=date.today() - timedelta(days=5), status='active', total_items=1
        )
        db.session.add(loan2)
        db.session.flush()
        c2 = copies_list[3]
        c2.status = 'loaned'
        item2 = LoanItem(loan_id=loan2.id, book_copy_id=c2.id, due_date=loan2.due_date, status='active')
        db.session.add(item2)

        # Overdue fine for Bob ($1.50/day * 5 days = $7.50)
        fine_bob = Fine(
            user_id=created_users['bob'].id, loan_id=loan2.id, loan_item_id=item2.id,
            fine_type='overdue', amount=7.50, paid_amount=0.00, balance=7.50,
            status='unpaid', issued_date=datetime.utcnow(), due_date=date.today() + timedelta(days=14),
            notes='5 days overdue fine on Introduction to Algorithms'
        )
        db.session.add(fine_bob)

        # Loan 3: Returned Loan for Alice (AI Modern Approach) with return record & paid fine
        loan3 = Loan(
            user_id=created_users['alice'].id, membership_id=mem_alice.id,
            branch_id=b_eng.id, issued_by_id=created_users['librarian'].id,
            loan_number='LN-202610-0003', issue_date=datetime.utcnow() - timedelta(days=25),
            due_date=date.today() - timedelta(days=11), status='returned', total_items=1
        )
        db.session.add(loan3)
        db.session.flush()
        c3 = copies_list[6]
        c3.status = 'available'
        item3 = LoanItem(
            loan_id=loan3.id, book_copy_id=c3.id,
            due_date=loan3.due_date, return_date=date.today() - timedelta(days=9),
            status='returned'
        )
        db.session.add(item3)
        db.session.flush()

        # Return record (2 days late)
        ret_rec = ReturnRecord(
            loan_id=loan3.id, loan_item_id=item3.id, book_copy_id=c3.id,
            returned_by_id=created_users['alice'].id, received_by_id=created_users['librarian'].id,
            return_date=datetime.utcnow() - timedelta(days=9), condition_on_return='Good',
            overdue_days=2, fine_amount=3.00, damage_fee=0.00, total_assessed=3.00,
            notes='Returned in pristine condition after 2 days overdue'
        )
        db.session.add(ret_rec)
        db.session.flush()

        fine_alice = Fine(
            user_id=created_users['alice'].id, loan_id=loan3.id, loan_item_id=item3.id,
            return_record_id=ret_rec.id, fine_type='overdue', amount=3.00,
            paid_amount=3.00, balance=0.00, status='paid',
            issued_date=datetime.utcnow() - timedelta(days=9), due_date=date.today() + timedelta(days=5),
            notes='Overdue fine settled immediately upon return'
        )
        db.session.add(fine_alice)
        db.session.flush()

        # Payment for Alice fine
        pmt_alice = FinePayment(
            fine_id=fine_alice.id, user_id=created_users['alice'].id,
            payment_method_id=pm_cash.id, received_by_id=created_users['librarian'].id,
            amount_paid=3.00, payment_date=datetime.utcnow() - timedelta(days=9),
            receipt_number='RCP-FINE-2026-0042', notes='Paid in cash at front desk'
        )
        db.session.add(pmt_alice)

        # Invoice for Alice fine
        inv_alice = Invoice(
            invoice_number='INV-2026-0042', user_id=created_users['alice'].id,
            total_amount=3.00, discount_amount=0.00, net_amount=3.00, status='paid',
            issue_date=date.today() - timedelta(days=9), due_date=date.today() - timedelta(days=9),
            notes='Circulation desk receipt for overdue fine'
        )
        db.session.add(inv_alice)
        db.session.flush()
        db.session.add(InvoiceItem(
            invoice_id=inv_alice.id, item_type='fine',
            description='2 Days Overdue fine - AI Modern Approach',
            quantity=1, unit_price=3.00, subtotal=3.00
        ))
        db.session.flush()

        # ---------------------------------------------------------
        # 12. Reservations & Queue Entries
        # ---------------------------------------------------------
        print("Seeding Reservations & Waiting Queues...")
        res1 = Reservation(
            user_id=created_users['sami'].id, book_id=created_books[3].id,  # DDIA
            branch_id=b_eng.id, reservation_date=datetime.utcnow() - timedelta(days=1),
            expiry_date=date.today() + timedelta(days=6), status='pending'
        )
        db.session.add(res1)
        db.session.flush()
        db.session.add(ReservationQueueEntry(
            reservation_id=res1.id, book_id=created_books[3].id,
            priority_rank=1, queue_status='waiting', queued_at=datetime.utcnow() - timedelta(days=1)
        ))

        res2 = Reservation(
            user_id=created_users['alice'].id, book_id=created_books[3].id,
            branch_id=b_eng.id, reservation_date=datetime.utcnow(),
            expiry_date=date.today() + timedelta(days=7), status='pending'
        )
        db.session.add(res2)
        db.session.flush()
        db.session.add(ReservationQueueEntry(
            reservation_id=res2.id, book_id=created_books[3].id,
            priority_rank=2, queue_status='waiting', queued_at=datetime.utcnow()
        ))
        db.session.flush()

        # ---------------------------------------------------------
        # 13. Suppliers, Purchase Orders, Book Requests, Acquisitions
        # ---------------------------------------------------------
        print("Seeding Acquisitions & Suppliers...")
        sup1 = Supplier(
            name='Academic Book Supplies Inc.', contact_person='Jonathan Vance',
            email='orders@academicbooksupplies.com', phone='+1-800-555-1212',
            address='1200 Industrial Parkway, Chicago, IL', website='www.academicbooksupplies.com',
            tax_id='TAX-US-991428', payment_terms='Net 30 Days'
        )
        sup2 = Supplier(
            name='Global Library Distributing Co.', contact_person='Elena Rostova',
            email='sales@globallibrarydist.com', phone='+1-888-444-2211',
            address='500 Harbor Blvd, Weehawken, NJ', payment_terms='Net 60 Days'
        )
        db.session.add_all([sup1, sup2])
        db.session.flush()

        # Purchase Order
        po1 = PurchaseOrder(
            po_number='PO-2026-001', supplier_id=sup1.id,
            ordered_by_id=created_users['admin'].id,
            order_date=date(2026, 1, 15), expected_date=date(2026, 1, 28),
            delivery_date=date(2026, 1, 27), total_amount=214.95,
            status='received', notes='Batch order for Software Engineering semester'
        )
        db.session.add(po1)
        db.session.flush()

        poi1 = PurchaseOrderItem(
            purchase_order_id=po1.id, book_id=created_books[0].id,
            title='Clean Code: A Handbook of Agile Software Craftsmanship',
            isbn='9780132350884', quantity_ordered=5, quantity_received=5,
            unit_cost=42.99, total_cost=214.95, status='received'
        )
        db.session.add(poi1)

        # Formal Acquisition record
        db.session.add(Acquisition(
            book_id=created_books[0].id, supplier_id=sup1.id,
            purchase_order_id=po1.id, received_by_id=created_users['librarian'].id,
            acquisition_type='purchase', acquisition_date=date(2026, 1, 27),
            cost=214.95, copies_count=5, notes='Received in excellent shape from Academic Book Supplies'
        ))

        # Patron book requests
        req1 = BookRequest(
            user_id=created_users['sami'].id,
            title='Designing Distributed Systems: Rapidly Developing Web Applications',
            author='Brendan Burns', publisher='O\'Reilly Media', isbn='9781491983645',
            publication_year=2018, reason='Essential reference for Web Engineering course research project',
            priority='high', status='approved', reviewer_id=created_users['librarian'].id,
            review_notes='Approved for purchase in next fiscal quarterly batch.'
        )
        req2 = BookRequest(
            user_id=created_users['dr_johnson'].id,
            title='Quantum Computing: An Applied Approach',
            author='Jack D. Hidary', publisher='Springer', isbn='9783030832735',
            publication_year=2021, reason='Advanced postgraduate seminar reading list',
            priority='medium', status='pending'
        )
        db.session.add_all([req1, req2])
        db.session.flush()

        # ---------------------------------------------------------
        # 14. Reviews, Review Votes, Reading Lists & Items
        # ---------------------------------------------------------
        print("Seeding Reviews & Reading Lists...")
        rev1 = Review(
            book_id=created_books[0].id, user_id=created_users['sami'].id,
            rating=5, title='Must-read classic for every aspiring software engineer!',
            content='Clean Code completely transformed how I think about variable names, function length, and separation of concerns. Robert Martin\'s principles on writing expressive code are directly applicable to any web project.',
            is_approved=True, helpful_count=4
        )
        rev2 = Review(
            book_id=created_books[3].id, user_id=created_users['alice'].id,
            rating=5, title='The best distributed systems book ever written',
            content='Martin Kleppmann breaks down replication, partitioning, consensus algorithms, and transactions with unparalleled clarity. An absolute masterpiece for systems engineering.',
            is_approved=True, helpful_count=2
        )
        db.session.add_all([rev1, rev2])
        db.session.flush()

        # Review Vote
        db.session.add(ReviewVote(review_id=rev1.id, user_id=created_users['bob'].id, is_helpful=True))
        db.session.add(ReviewVote(review_id=rev1.id, user_id=created_users['dr_johnson'].id, is_helpful=True))

        # Reading list for Sami
        rl_sami = ReadingList(
            user_id=created_users['sami'].id,
            name='CSE601330 Web Engineering Core Reading',
            description='Key textbooks and reference material for the Web Engineering semester course.',
            is_public=True
        )
        db.session.add(rl_sami)
        db.session.flush()

        db.session.add(ReadingListItem(
            reading_list_id=rl_sami.id, book_id=created_books[0].id,
            notes='Focus on chapters 1 through 6 on clean functions and naming', status='completed'
        ))
        db.session.add(ReadingListItem(
            reading_list_id=rl_sami.id, book_id=created_books[3].id,
            notes='Study Chapter 5 and 7 on data replication and transactions', status='reading'
        ))
        db.session.add(ReadingListItem(
            reading_list_id=rl_sami.id, book_id=created_books[4].id,
            notes='Refactoring catalog for legacy code assignment', status='plan_to_read'
        ))
        db.session.flush()

        # ---------------------------------------------------------
        # 15. Notifications, Announcements, Feedbacks, Audit Logs
        # ---------------------------------------------------------
        print("Seeding Communications, Announcements & Audit Trail...")
        # Announcements
        anc1 = Announcement(
            title='Extended Library Opening Hours for Final Exam Season',
            content='Main Campus Library will remain open 24/7 starting Monday next week through the end of the examination period. Quiet study carrels and group conference rooms can be booked in advance.',
            author_id=created_users['superadmin'].id, priority='important', is_published=True
        )
        anc2 = Announcement(
            title='New IEEE and ACM Digital Library Subscriptions Live',
            content='All enrolled students and faculty members now have direct on-campus access to the complete IEEE Xplore and ACM Digital Library catalogs through university IP authentication.',
            author_id=created_users['admin'].id, priority='normal', is_published=True
        )
        db.session.add_all([anc1, anc2])

        # Notifications
        db.session.add(Notification(
            user_id=created_users['sami'].id,
            title='Book Due Date Reminder',
            message='Clean Code is due in 11 days. Please ensure it is returned or renewed on time.',
            notification_type='due_date', is_read=False
        ))
        db.session.add(Notification(
            user_id=created_users['bob'].id,
            title='Overdue Notice',
            message='Introduction to Algorithms is 5 days overdue. A fine charge of $7.50 has been recorded.',
            notification_type='overdue', is_read=False
        ))

        # Feedback
        fb1 = Feedback(
            user_id=created_users['sami'].id,
            subject='Additional power outlets in second floor study carrels',
            category='suggestion',
            message='Could the university facilities team install additional grounded outlets near Table 12 on the second floor? During peak hours many laptops run out of charge.',
            status='resolved',
            admin_response='Thank you for the suggestion! Four multi-plug surge protected strips were installed at Table 12 yesterday.',
            responded_by_id=created_users['admin'].id
        )
        db.session.add(fb1)

        # Audit Logs
        db.session.add(AuditLog(
            user_id=created_users['superadmin'].id, action='SEED_DATABASE',
            entity_type='System', details='System database initialized with comprehensive sample dataset',
            ip_address='127.0.0.1'
        ))
        db.session.add(AuditLog(
            user_id=created_users['librarian'].id, action='ISSUE_BOOK',
            entity_type='Loan', entity_id=loan1.id,
            details=f"Checked out Clean Code to {created_users['sami'].username}",
            ip_address='127.0.0.1'
        ))

        db.session.commit()
        print("\n========================================================")
        print("DATABASE SEEDING COMPLETED SUCCESSFULLY!")
        print("Total models populated across 53 SQLAlchemy tables.")
        print("========================================================")
        print("\nDemo Login Credentials:")
        print("  Super Admin:     superadmin   / Admin@123")
        print("  Admin:           admin        / Admin@123")
        print("  Librarian:       librarian    / Lib@123")
        print("  Student (Sami):  sami         / Student@123")
        print("  Student (Alice): alice        / Student@123")
        print("  Faculty:         dr_johnson   / Faculty@123")
        print("========================================================\n")


if __name__ == '__main__':
    seed_database()

