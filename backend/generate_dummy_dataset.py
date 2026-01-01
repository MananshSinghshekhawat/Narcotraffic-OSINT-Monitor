import sqlite3
import csv
import random
from faker import Faker
import json
from datetime import datetime, timedelta
import os

# Initialize Faker with English locale
fake = Faker('en_US')

# Database connection
db_path = 'db.sqlite3'

# Lists to store generated data
accounts = []
posts = []
relationships = []

# High-risk keywords and phrases for generating suspicious content
high_risk_keywords = [
    'pills', 'meds', 'candy', 'gummy', 'supply', 'stock', 'quality', 'pure',
    'delivery', 'shipping', 'worldwide', 'international', 'fast', 'express',
    'discreet', 'secure', 'private', 'stealth', 'packaging', 'safe',
    'contact', 'DM', 'direct message', 'PM', 'private message',
    'payment', 'crypto', 'bitcoin', 'btc', 'paypal', 'venmo',
    'weed', 'cannabis', 'marijuana', 'pot', 'herb', 'green',
    'coke', 'blow', 'snow', 'white', 'powder', 'crack',
    'heroin', 'smack', 'dope', 'junk', 'horse',
    'lsd', 'acid', 'tabs', 'blotter', 'trip',
    'ecstasy', 'mdma', 'molly', 'x', 'e',
    'meth', 'crystal', 'ice', 'glass', 'speed',
    'xanax', 'bars', 'tranks', 'benzos',
    'adderall', 'speed', 'uppers',
    'opioids', 'oxy', 'percocet', 'vicodin',
    'dealer', 'supplier', 'distributor', 'connect', 'source',
    'best', 'premium', 'top', 'grade', 'quality',
    'buy', 'sell', 'for sale', 'available', 'in stock',
    'price', 'cheap', 'discount', 'wholesale', 'bulk'
]

high_risk_phrases = [
    'DM for details',
    'DM for price',
    'Contact for more info',
    'Fast delivery available',
    'Worldwide shipping',
    'Discreet packaging',
    '100% secure',
    'Payment via crypto',
    'Bitcoin accepted',
    'Wickr: ',
    'Signal: ',
    'New batch arrived',
    'Fresh stock',
    'Limited quantity',
    'Quality guaranteed',
    'Fast shipping worldwide',
    'Anonymous delivery',
    'Private transaction',
    'No questions asked',
    'Best prices guaranteed',
    'Trusted source',
    'Verified supplier',
    'Discrete communication',
    'Secure payment',
    'Immediate delivery',
    'Same day shipping',
    'Next day delivery',
    'Trackable shipping',
    'Safe handling',
    'Premium quality',
    'Top shelf',
    'Grade A',
    'Lab tested',
    'Pure product',
    'High potency',
    'Fast acting',
    'Long lasting',
    'Safe to use',
    'Discrete billing',
    'Anonymous shipping',
    'Secure checkout',
    'Verified reviews',
    'Trusted seller',
    'Fast response',
    '24/7 availability',
    'Direct from source',
    'No middleman',
    'Best in market',
    'Premium selection',
    'Quality assured',
    'Fast processing',
    'Secure delivery',
    'Private handling',
    'Discreet service'
]

# Normal content phrases for contrast
normal_phrases = [
    'Just had a great day at the beach',
    'Loving this weather',
    'Cooking dinner tonight',
    'Working on a new project',
    'Excited for the weekend',
    'Reading a good book',
    'Enjoying some music',
    'Spending time with family',
    'Hanging out with friends',
    'Working out at the gym',
    'Learning something new',
    'Trying a new recipe',
    'Watching a movie',
    'Playing video games',
    'Taking a walk in the park',
    'Enjoying nature',
    'Learning to code',
    'Working on my garden',
    'Going for a hike',
    'Practicing yoga',
    'Meditating',
    'Volunteering at the shelter',
    'Attending a workshop',
    'Going to a concert',
    'Visiting a museum',
    'Shopping at the market',
    'Having coffee with friends',
    'Planning a vacation',
    'Learning photography',
    'Cooking healthy meals',
    'Practicing a new language',
    'Playing with my pets',
    'Cleaning my apartment',
    'Organizing my workspace',
    'Setting new goals',
    'Working on personal growth',
    'Reading industry news',
    'Networking with professionals',
    'Attending a conference',
    'Volunteering for a cause'
]

def generate_username():
    """Generate a username similar to social media handles"""
    prefixes = ['@', '']
    base_names = [
        'deal', 'secure', 'meds', 'supply', 'stock', 'quality', 'pure',
        'delivery', 'fast', 'discreet', 'private', 'crypto', 'btc',
        'weed', 'cannabis', 'pills', 'candy', 'gummy', 'supplier',
        'connect', 'source', 'best', 'premium', 'top', 'grade',
        'buy', 'sell', 'shop', 'store', 'market', 'shopper', 'vendor',
        'alpha', 'beta', 'gamma', 'delta', 'elite', 'pro', 'vip', 'gold',
        'silver', 'diamond', 'platinum', 'king', 'queen', 'boss', 'master',
        'captain', 'chief', 'director', 'manager', 'expert', 'guru', 'wizard'
    ]
    
    suffixes = [
        'xyz', 'abc', '123', '456', '789', '007', '247', '24x7',
        'pro', 'vip', 'gold', 'premium', 'elite', 'secure', 'private',
        'fast', 'quick', 'swift', 'rapid', 'express', 'direct',
        'supply', 'stock', 'deal', 'shop', 'store', 'market',
        'alpha', 'beta', 'gamma', 'omega', 'prime', 'main', 'top',
        'first', 'best', 'top', 'high', 'max', 'pro', 'expert',
        'user', 'agent', 'dealer', 'supplier', 'source', 'connect'
    ]
    
    prefix = random.choice(prefixes)
    base = random.choice(base_names)
    suffix = random.choice(suffixes)
    number = random.randint(10, 999)
    
    return f"{prefix}{base}_{suffix}{number}"

def generate_account():
    """Generate a fake account"""
    username = generate_username()
    return {
        'username': username,
        'email': fake.email(),
        'full_name': fake.name(),
        'bio': fake.sentence(nb_words=10),
        'location': fake.city() + ', ' + fake.country(),
        'join_date': fake.date_between(start_date='-2y', end_date='today'),
        'is_suspicious': random.choice([True, False, False, False])  # Only 25% are suspicious
    }

def generate_post(account_id):
    """Generate a fake post"""
    # Decide if this should be a high-risk post (30% chance)
    is_high_risk = random.random() < 0.3
    
    if is_high_risk:
        # Generate high-risk content
        content_parts = []
        
        # Add some normal phrases to make it look realistic
        if random.random() < 0.6:
            content_parts.append(random.choice(normal_phrases))
        
        # Add high-risk keywords
        num_keywords = random.randint(1, 3)
        for _ in range(num_keywords):
            content_parts.append(random.choice(high_risk_keywords))
        
        # Add high-risk phrases
        num_phrases = random.randint(1, 2)
        for _ in range(num_phrases):
            content_parts.append(random.choice(high_risk_phrases))
        
        # Add emojis that might be used in coded language
        if random.random() < 0.4:
            content_parts.append('🍬')
            content_parts.append('💊')
            content_parts.append('📦')
        
        content = ' '.join(content_parts)
    else:
        # Generate normal content
        content = random.choice(normal_phrases)
        if random.random() < 0.3:
            content += ' ' + fake.sentence(nb_words=random.randint(5, 15))
    
    return {
        'account_id': account_id,
        'content': content,
        'created_at': fake.date_time_between(start_date='-1y', end_date='now'),
        'likes_count': random.randint(0, 1000),
        'shares_count': random.randint(0, 100),
        'is_high_risk': is_high_risk
    }

def generate_relationship(follower_count, followee_count):
    """Generate a follower relationship"""
    return {
        'follower_id': random.randint(1, follower_count),
        'followee_id': random.randint(1, followee_count),
        'created_at': fake.date_time_between(start_date='-1y', end_date='now')
    }

def create_database_tables():
    """Create the necessary tables in the database if they don't exist"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create accounts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dummy_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT,
            full_name TEXT,
            bio TEXT,
            location TEXT,
            join_date DATE,
            is_suspicious BOOLEAN DEFAULT 0
        )
    ''')
    
    # Create posts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dummy_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER,
            content TEXT,
            created_at DATETIME,
            likes_count INTEGER DEFAULT 0,
            shares_count INTEGER DEFAULT 0,
            is_high_risk BOOLEAN DEFAULT 0,
            FOREIGN KEY (account_id) REFERENCES dummy_accounts (id)
        )
    ''')
    
    # Create relationships table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dummy_relationships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            follower_id INTEGER,
            followee_id INTEGER,
            created_at DATETIME,    
            FOREIGN KEY (follower_id) REFERENCES dummy_accounts (id),
            FOREIGN KEY (followee_id) REFERENCES dummy_accounts (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def insert_data_to_db():
    """Insert generated data into the database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Insert accounts
    for account in accounts:
        cursor.execute('''
            INSERT OR IGNORE INTO dummy_accounts 
            (username, email, full_name, bio, location, join_date, is_suspicious)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            account['username'], account['email'], account['full_name'],
            account['bio'], account['location'], account['join_date'], 
            account['is_suspicious']
        ))
    
    # Insert posts
    for post in posts:
        cursor.execute('''
            INSERT INTO dummy_posts 
            (account_id, content, created_at, likes_count, shares_count, is_high_risk)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            post['account_id'], post['content'], post['created_at'],
            post['likes_count'], post['shares_count'], post['is_high_risk']
        ))
    
    # Insert relationships
    for relationship in relationships:
        cursor.execute('''
            INSERT INTO dummy_relationships 
            (follower_id, followee_id, created_at)
            VALUES (?, ?, ?)
        ''', (
            relationship['follower_id'], 
            relationship['followee_id'], 
            relationship['created_at']
        ))
    
    conn.commit()
    conn.close()

def create_cases_in_osint_models():
    """Create cases in the OSINT models using Django ORM"""
    import os
    import django
    from django.db.models import Max
    
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'narcotraffic_backend.settings')
    django.setup()
    
    # Import Django models
    from osint_monitor.models import Account as OSINTAccount, Case, User
    
    # Get all existing accounts
    all_accounts = list(OSINTAccount.objects.all())
    
    # Get admin user
    admin_user = User.objects.filter(email='admin@admin.com').first()
    if not admin_user:
        admin_user = User.objects.filter(is_superuser=True).first()
    if not admin_user:
        admin_user = User.objects.first()
    
    # Create 30 cases
    case_statuses = ['open', 'in_progress', 'closed', 'archived']
    case_titles = [
        'Suspicious Drug Trafficking Activity',
        'High-Risk Account Investigation',
        'Cross-Platform Coordination Analysis',
        'Financial Transaction Monitoring',
        'Network Analysis and Connections',
        'Social Media Monitoring Case',
        'Undercover Investigation',
        'International Coordination Case',
        'Digital Forensics Investigation',
        'Money Laundering Detection',
        'Clandestine Laboratory Investigation',
        'Distribution Network Analysis',
        'Prescription Drug Monitoring',
        'Synthetic Drug Trafficking',
        'Cryptocurrency Investigation',
        'Dark Web Monitoring Case',
        'Transportation Analysis',
        'Communication Intercepts',
        'Asset Forfeiture Case',
        'International Cooperation Case',
        'Organized Crime Network',
        'Bulk Cash Smuggling',
        'Money Service Business',
        'Precursor Chemicals',
        'Border Security Case',
        'Maritime Interdiction',
        'Aviation Security',
        'Cybercrime Integration',
        'Financial Institution Monitoring',
        'Law Enforcement Coordination'
    ]
    
    # Get current max case ID to avoid conflicts
    max_case = Case.objects.aggregate(max_id=Max('case_id'))
    if max_case['max_id'] and max_case['max_id'].startswith('CASE-'):
        start_id = int(max_case['max_id'].split('-')[1]) + 1
    else:
        start_id = 1000
    
    for i in range(30):
        # Select a random account
        main_account = random.choice(all_accounts) if all_accounts else None
        
        case_id = f'CASE-{start_id + i}'
        
        # Check if case ID already exists, if so, increment
        while Case.objects.filter(case_id=case_id).exists():
            start_id += 1
            case_id = f'CASE-{start_id}'
        
        case = Case.objects.create(
            case_id=case_id,
            title=case_titles[i % len(case_titles)],
            summary=f'This is a detailed summary for case {case_id} related to account {main_account.username if main_account else "Unknown"}. The case involves investigation of suspicious activities and potential drug trafficking operations.',
            main_account=main_account,
            owner=admin_user,
            status=random.choice(case_statuses)
        )
        
        print(f'Created case {case.case_id}: {case.title}')


def export_to_csv():
    """Export generated data to CSV files"""
    # Export accounts to CSV
    with open('dummy_accounts.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['username', 'email', 'full_name', 'bio', 'location', 'join_date', 'is_suspicious']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for account in accounts:
            writer.writerow(account)
    
    # Export posts to CSV
    with open('dummy_posts.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['account_id', 'content', 'created_at', 'likes_count', 'shares_count', 'is_high_risk']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for post in posts:
            writer.writerow(post)
    
    # Export relationships to CSV
    with open('dummy_relationships.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['follower_id', 'followee_id', 'created_at']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for relationship in relationships:
            writer.writerow(relationship)
    
    print("CSV files created: dummy_accounts.csv, dummy_posts.csv, dummy_relationships.csv")

def generate_sql_inserts():
    """Generate SQL INSERT statements"""
    sql_statements = []
    
    # Generate INSERT statements for accounts
    for account in accounts:
        sql = f"""
INSERT INTO dummy_accounts (username, email, full_name, bio, location, join_date, is_suspicious) 
VALUES ('{account['username']}', '{account['email']}', '{account['full_name']}', 
        '{account['bio']}', '{account['location']}', '{account['join_date']}', 
        {1 if account['is_suspicious'] else 0});"""
        sql_statements.append(sql)
    
    # Generate INSERT statements for posts
    for post in posts:
        sql = f"""
INSERT INTO dummy_posts (account_id, content, created_at, likes_count, shares_count, is_high_risk) 
VALUES ({post['account_id']}, '{post['content'].replace("'", "''")}', 
        '{post['created_at']}', {post['likes_count']}, {post['shares_count']}, 
        {1 if post['is_high_risk'] else 0});"""
        sql_statements.append(sql)
    
    # Generate INSERT statements for relationships
    for relationship in relationships:
        sql = f"""
INSERT INTO dummy_relationships (follower_id, followee_id, created_at) 
VALUES ({relationship['follower_id']}, {relationship['followee_id']}, 
        '{relationship['created_at']}');"""
        sql_statements.append(sql)
    
    # Write to file
    with open('dummy_data_inserts.sql', 'w', encoding='utf-8') as f:
        for statement in sql_statements:
            f.write(statement + '\n')
    
    print("SQL insert statements saved to: dummy_data_inserts.sql")

def main():
    print("Generating dummy dataset for Narcotraffic OSINT Monitor...")
    
    # Create database tables
    create_database_tables()
    
    # Generate 100 fake accounts
    print("Generating 100 fake accounts...")
    for i in range(100):
        account = generate_account()
        accounts.append(account)
        if (i + 1) % 20 == 0:
            print(f"Generated {i + 1}/100 accounts")
    
    # Generate 400 fake posts
    print("Generating 400 fake posts...")
    for i in range(400):
        # Randomly select an account for this post
        account_id = random.randint(1, len(accounts))
        post = generate_post(account_id)
        posts.append(post)
        if (i + 1) % 50 == 0:
            print(f"Generated {i + 1}/400 posts")
    
    # Generate follower relationships (about 800 relationships for network graph)
    print("Generating 800 follower relationships...")
    for i in range(800):
        relationship = generate_relationship(len(accounts), len(accounts))
        # Make sure follower and followee are different
        while relationship['follower_id'] == relationship['followee_id']:
            relationship = generate_relationship(len(accounts), len(accounts))
        relationships.append(relationship)
        if (i + 1) % 100 == 0:
            print(f"Generated {i + 1}/800 relationships")
    
    # Insert data into database
    print("Inserting data into database...")
    insert_data_to_db()
    print("Data successfully inserted into database!")
    
    # Now create cases for the OSINT models
    print("Creating cases in OSINT models...")
    create_cases_in_osint_models()
    
    # Export to CSV
    print("Exporting data to CSV files...")
    export_to_csv()
    
    # Generate SQL INSERT statements
    print("Generating SQL INSERT statements...")
    generate_sql_inserts()
    
    # Print summary
    suspicious_accounts = sum(1 for acc in accounts if acc['is_suspicious'])
    high_risk_posts = sum(1 for post in posts if post['is_high_risk'])
    
    print("\n" + "="*50)
    print("DATASET GENERATION SUMMARY")
    print("="*50)
    print(f"Accounts generated: {len(accounts)}")
    print(f"Suspicious accounts: {suspicious_accounts} ({suspicious_accounts/len(accounts)*100:.1f}%)")
    print(f"Posts generated: {len(posts)}")
    print(f"High-risk posts: {high_risk_posts} ({high_risk_posts/len(posts)*100:.1f}%)")
    print(f"Relationships generated: {len(relationships)}")
    print(f"Cases generated: 30")
    print("\nFiles created:")
    print("- Database entries in db.sqlite3")
    print("- dummy_accounts.csv")
    print("- dummy_posts.csv") 
    print("- dummy_relationships.csv")
    print("- dummy_data_inserts.sql")
    print("\nDataset ready for testing the Narcotraffic OSINT Monitor!")

if __name__ == "__main__":
    main()