#!/usr/bin/env python3
"""
Firefly III Data Population Script
Adds dummy data to Firefly III using the REST API
"""

import requests
import json
import time

# Configuration
FIREFLY_URL = "http://localhost:8080"
API_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJhdWQiOiIxIiwianRpIjoiNWRkYjJmMWE0MWE0ZDFmMGVlOTRhZWJlOWJlYzIzYmQ3YWEyMzE3Yzk4ZDQyMGVmMTIzZmU0N2U5YWVkMDQ2MjA3NzBlMWMxZDk2ZDgyYWUiLCJpYXQiOjE3Njk0OTgyMTIuNzAzMzYzLCJuYmYiOjE3Njk0OTgyMTIuNzAzMzY4LCJleHAiOjE4MDEwMzQyMTIuNTkwMzcxLCJzdWIiOiIxIiwic2NvcGVzIjpbXX0.slV4yiisKkEE0S1pgGXM4wTBDWIqIUwEgiPwUQe0N7ssLfWcFeaf4LBB45hsziZ9uOs73300rMdUearwcr2KktB3oUJXOU7DWFb2azycsB_rUxIT_G0_fgB4fNmrAHg9INykiPxdgXELyFOe6QTh729OjRmnymn2wExm7s8cQb57fZzAqMiemsGPEZOrISviA18OsiIaq--i-3VfLv9W26_-ah7x3OvwBE-MaeIFeGihyVHp4QFMvK13Bk6rkJZqCOXFZfV9VgX18HQHLHVEhXvCmXtgomD4ohquI8l6VcUyAQ2dCbvpz7L0SzDRBQZiHsqSCUuSY-EYaCHFpiJxz2-iMFOPMsJw-5x0A7roVzs2RG4awwvHSqxsnrq3cN1M_xUcavovyEq0rKSEHTQ5V4LjjazYIFJf6Lt_9K0LwlQs5jGSyzcRhrbgm1-2XvAtQWGW1tAZ_gLPPZWqE6R1GNeM0eqJUW8wmUX-4yPS4lqpNy-WfJVfJn40HZ81bnNimwmzYhZKPwIlV1YZspEjbgYOUTT7ewCpIZEDSKpei3jbHWoOLeAqOVvFD4kyTFiR1LUeRZZvuh-ba20ORTn1uBxQ1fDiMFnAcW_sZGv--q9DsaYTYsoznAN5H-kmcrjoUf-qg7j8M4xH0W3h4XdtIhp3L8s9A64ws9zJfLJMw2s"

HEADERS = {
    'Authorization': f'Bearer {API_TOKEN}',
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}

# Sample transactions
TRANSACTIONS = [
    {"type": "withdrawal", "date": "2026-01-01", "amount": 5625, "desc": "إيجار يناير - January Rent", "source": "K3", "dest": "Landlord", "category": "Rent"},
    {"type": "withdrawal", "date": "2026-01-03", "amount": 433, "desc": "فاتورة الكهرباء - Electricity", "source": "K3", "dest": "SEC", "category": "Utilities"},
    {"type": "withdrawal", "date": "2026-01-05", "amount": 470, "desc": "بقالة - Groceries", "source": "K3", "dest": "Danube", "category": "Food"},
    {"type": "withdrawal", "date": "2026-01-06", "amount": 168, "desc": "بنزين - Gas", "source": "K3", "dest": "Aramco", "category": "Transport"},
    {"type": "withdrawal", "date": "2026-01-08", "amount": 256, "desc": "مطعم - Restaurant", "source": "K3", "dest": "Restaurant", "category": "Dining"},
    {"type": "withdrawal", "date": "2026-01-10", "amount": 327, "desc": "كارفور - Carrefour", "source": "K3", "dest": "Carrefour", "category": "Shopping"},
    {"type": "withdrawal", "date": "2026-01-12", "amount": 370, "desc": "بندة - Panda", "source": "K3", "dest": "Panda", "category": "Food"},
    {"type": "withdrawal", "date": "2026-01-14", "amount": 172, "desc": "جرير - Jarir", "source": "K3", "dest": "Jarir", "category": "Shopping"},
    {"type": "withdrawal", "date": "2026-01-16", "amount": 159, "desc": "بنزين - Gas", "source": "K3", "dest": "Aramco", "category": "Transport"},
    {"type": "withdrawal", "date": "2026-01-18", "amount": 357, "desc": "مطعم - Italian Restaurant", "source": "K3", "dest": "Restaurant", "category": "Dining"},
    {"type": "withdrawal", "date": "2026-01-20", "amount": 133, "desc": "صيدلية - Pharmacy", "source": "K3", "dest": "Nahdi", "category": "Health"},
    {"type": "withdrawal", "date": "2026-01-22", "amount": 120, "desc": "سينما - Cinema", "source": "K3", "dest": "VOX", "category": "Entertainment"},
    {"type": "withdrawal", "date": "2026-01-24", "amount": 281, "desc": "صيانة سيارة - Car Service", "source": "K3", "dest": "Auto Service", "category": "Transport"},
    {"type": "withdrawal", "date": "2026-01-26", "amount": 335, "desc": "بقالة - Groceries", "source": "K3", "dest": "Hyper Panda", "category": "Food"},
]

def create_transaction(trans):
    """Create a single transaction"""
    payload = {
        "error_if_duplicate_hash": False,
        "apply_rules": True,
        "transactions": [{
            "type": trans["type"],
            "date": trans["date"],
            "amount": str(trans["amount"]),
            "description": trans["desc"],
            "source_name": trans["source"],
            "destination_name": trans["dest"],
            "category_name": trans.get("category", "")
        }]
    }
    
    response = requests.post(
        f"{FIREFLY_URL}/api/v1/transactions",
        headers=HEADERS,
        json=payload
    )
    return response.status_code == 200 or response.status_code == 201

def main():
    print("=" * 60)
    print("FIREFLY III - ADDING DUMMY TRANSACTIONS")
    print("=" * 60)
    print(f"Server: {FIREFLY_URL}")
    print(f"Transactions to add: {len(TRANSACTIONS)}")
    print("=" * 60)
    
    successful = 0
    failed = 0
    
    for i, trans in enumerate(TRANSACTIONS, 1):
        try:
            if create_transaction(trans):
                successful += 1
                print(f"✓ {i}. {trans['desc'][:40]} - {trans['amount']} SAR")
            else:
                failed += 1
                print(f"✗ {i}. {trans['desc'][:40]} - FAILED")
            time.sleep(0.3)  # Rate limiting
        except Exception as e:
            failed += 1
            print(f"✗ {i}. Error: {e}")
    
    print("\n" + "=" * 60)
    print(f"COMPLETE! ✓ {successful} / ✗ {failed}")
    print("=" * 60)

if __name__ == "__main__":
    main()
