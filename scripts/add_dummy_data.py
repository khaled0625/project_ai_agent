#!/usr/bin/env python3
"""
Actual Budget Data Population Script
Populates your Actual Budget server with dummy data in SAR currency

Requirements:
    pip install actual-budget-api --break-system-packages

Usage:
    python3 populate_actual_budget_complete.py
"""

import json
from datetime import datetime
from actual import Actual
from actual.queries import create_account, create_transaction

# Configuration
SERVER_URL = "http://localhost:5006"
PASSWORD = "Khaled123"
SYNC_ID = "438be8b2-3325-4ccb-b516-c788deb99206"
DATA_FILE = "actual_budget_dummy_data.json"

def load_data():
    """Load the dummy data from JSON file"""
    print("📂 Loading dummy data...")
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def main():
    print("=" * 60)
    print("ACTUAL BUDGET - DATA POPULATION TOOL")
    print("=" * 60)
    print(f"Server: {SERVER_URL}")
    print(f"Budget ID: {SYNC_ID}")
    print(f"Currency: SAR (Saudi Riyal) 🇸🇦")
    print("=" * 60)
    
    # Load data
    data = load_data()
    print(f"✓ Loaded {len(data['accounts'])} accounts")
    print(f"✓ Loaded {len(data['categories'])} category groups")
    print(f"✓ Loaded {len(data['transactions'])} transactions")
    print()
    
    try:
        # Connect to Actual Budget
        print("🔌 Connecting to Actual Budget server...")
        with Actual(
            base_url=SERVER_URL,
            password=PASSWORD,
            file=SYNC_ID,
            encryption_password=None  # Set if your budget is encrypted
        ) as actual:
            
            # Step 1: Create Accounts
            print("\n" + "=" * 60)
            print("STEP 1: Creating Accounts")
            print("=" * 60)
            
            account_map = {}
            for acc_data in data['accounts']:
                print(f"Creating account: {acc_data['name']} ({acc_data['balance']} SAR)")
                
                # Create account
                account = create_account(
                    actual.session,
                    name=acc_data['name'],
                    balance=int(acc_data['balance'] * 100),  # Convert to cents
                    off_budget=acc_data.get('offbudget', False)
                )
                
                account_map[acc_data['name']] = account
                print(f"  ✓ Created: {acc_data['name']}")
            
            # Commit accounts
            actual.commit()
            print(f"\n✅ Successfully created {len(account_map)} accounts!")
            
            # Step 2: Create Category Groups and Categories
            print("\n" + "=" * 60)
            print("STEP 2: Creating Categories")
            print("=" * 60)
            
            category_map = {}
            for group_data in data['categories']:
                group_name = group_data['group']
                print(f"\nGroup: {group_name}")
                
                # Create category group
                category_group = actual.session.query(actual.Category).filter_by(
                    name=group_name,
                    is_income=group_name == "Income"
                ).first()
                
                if not category_group:
                    category_group = actual.Category(
                        name=group_name,
                        is_income=(group_name == "Income")
                    )
                    actual.session.add(category_group)
                    actual.session.flush()
                
                # Create categories within the group
                for cat_data in group_data['categories']:
                    cat_name = cat_data['name']
                    
                    category = actual.Category(
                        name=cat_name,
                        group_id=category_group.id,
                        is_income=(group_name == "Income")
                    )
                    actual.session.add(category)
                    actual.session.flush()
                    
                    category_map[cat_name] = category
                    print(f"  ✓ {cat_name} (Budget: {cat_data['budgeted']} SAR)")
                    
                    # Set budget amount for current month
                    if cat_data['budgeted'] > 0:
                        current_month = datetime.now().strftime("%Y-%m")
                        budget_amount = actual.Budget(
                            category_id=category.id,
                            month=current_month,
                            amount=int(cat_data['budgeted'] * 100)  # Convert to cents
                        )
                        actual.session.add(budget_amount)
            
            actual.commit()
            print(f"\n✅ Successfully created {len(category_map)} categories!")
            
            # Step 3: Create Transactions
            print("\n" + "=" * 60)
            print("STEP 3: Creating Transactions")
            print("=" * 60)
            
            for i, trans_data in enumerate(data['transactions'], 1):
                account = account_map.get(trans_data['account'])
                category = category_map.get(trans_data['category'])
                
                if not account:
                    print(f"  ⚠️  Skipping transaction {i}: Account '{trans_data['account']}' not found")
                    continue
                
                if not category:
                    print(f"  ⚠️  Skipping transaction {i}: Category '{trans_data['category']}' not found")
                    continue
                
                # Create transaction
                transaction = create_transaction(
                    actual.session,
                    date=datetime.strptime(trans_data['date'], "%Y-%m-%d").date(),
                    account_id=account.id,
                    payee_name=trans_data['payee'],
                    notes=trans_data.get('notes', ''),
                    category_id=category.id,
                    amount=int(trans_data['amount'] * 100)  # Convert to cents
                )
                
                if i % 5 == 0:
                    print(f"  ✓ Created {i}/{len(data['transactions'])} transactions...")
            
            actual.commit()
            print(f"\n✅ Successfully created {len(data['transactions'])} transactions!")
            
            # Step 4: Summary
            print("\n" + "=" * 60)
            print("SETUP COMPLETE! 🎉")
            print("=" * 60)
            print(f"✓ Accounts created: {len(account_map)}")
            print(f"✓ Categories created: {len(category_map)}")
            print(f"✓ Transactions created: {len(data['transactions'])}")
            print(f"\nYour Actual Budget is now populated with dummy data!")
            print(f"Access it at: {SERVER_URL}")
            print("=" * 60)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())