#!/usr/bin/env python3
"""
ezBookkeeping Dummy Data Script
Adds dummy transactions using the MCP API
"""

import requests
import json
from datetime import datetime

# Configuration
EZBOOKKEEPING_URL = "http://localhost:8080"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjIxNjMwMjQyNzkwMzk1OTU2NTgiLCJqdGkiOiIzODAwMDYzNjcxMzcyMDg3Mjk2IiwidXNlcm5hbWUiOiJraGFsZWQiLCJ0eXBlIjo1LCJpYXQiOjE3Njk1NDI2NDUsImV4cCI6MTgwMTA3ODY0NX0.C_xlwUfG5m1puWd3mkMnkJ-81qBrRSg6op8acYJNnHQ"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# Sample transactions (SAR)
TRANSACTIONS = [
    {"type": "expense", "date": "2026-01-01T12:00:00Z", "amount": "5625", "category": "Rent", "account": "Main Account", "comment": "إيجار يناير - January Rent"},
    {"type": "expense", "date": "2026-01-03T10:00:00Z", "amount": "433", "category": "Utilities", "account": "Main Account", "comment": "فاتورة الكهرباء - Electricity"},
    {"type": "expense", "date": "2026-01-05T15:00:00Z", "amount": "470", "category": "Food", "account": "Main Account", "comment": "بقالة - Groceries"},
    {"type": "expense", "date": "2026-01-06T09:00:00Z", "amount": "168", "category": "Transport", "account": "Main Account", "comment": "بنزين - Gas"},
    {"type": "expense", "date": "2026-01-08T20:00:00Z", "amount": "256", "category": "Food", "account": "Main Account", "comment": "مطعم - Restaurant"},
    {"type": "expense", "date": "2026-01-10T14:00:00Z", "amount": "327", "category": "Shopping", "account": "Main Account", "comment": "كارفور - Carrefour"},
    {"type": "expense", "date": "2026-01-12T11:00:00Z", "amount": "370", "category": "Food", "account": "Main Account", "comment": "بندة - Panda"},
    {"type": "expense", "date": "2026-01-14T16:00:00Z", "amount": "172", "category": "Shopping", "account": "Main Account", "comment": "جرير - Jarir"},
    {"type": "expense", "date": "2026-01-16T08:00:00Z", "amount": "159", "category": "Transport", "account": "Main Account", "comment": "بنزين - Gas"},
    {"type": "expense", "date": "2026-01-18T19:00:00Z", "amount": "357", "category": "Food", "account": "Main Account", "comment": "مطعم إيطالي - Italian Restaurant"},
    {"type": "expense", "date": "2026-01-20T10:00:00Z", "amount": "133", "category": "Health", "account": "Main Account", "comment": "صيدلية - Pharmacy"},
    {"type": "expense", "date": "2026-01-22T21:00:00Z", "amount": "120", "category": "Entertainment", "account": "Main Account", "comment": "سينما - Cinema"},
    {"type": "expense", "date": "2026-01-24T13:00:00Z", "amount": "281", "category": "Transport", "account": "Main Account", "comment": "صيانة سيارة - Car Service"},
    {"type": "expense", "date": "2026-01-26T17:00:00Z", "amount": "335", "category": "Food", "account": "Main Account", "comment": "بقالة نهاية الأسبوع - Weekend Groceries"},
    {"type": "income", "date": "2026-01-01T08:00:00Z", "amount": "15000", "category": "Salary", "account": "Main Account", "comment": "راتب شهري - Monthly Salary"},
]

def mcp_call(method, params=None):
    """Make an MCP call"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params or {}
    }
    response = requests.post(f"{EZBOOKKEEPING_URL}/mcp", headers=HEADERS, json=payload)
    return response.json()

def add_transaction(trans):
    """Add a transaction via MCP"""
    params = {
        "name": "add_transaction",
        "arguments": {
            "type": trans["type"],
            "time": trans["date"],
            "category_name": trans["category"],
            "account_name": trans["account"],
            "amount": trans["amount"],
            "comment": trans["comment"]
        }
    }
    return mcp_call("tools/call", params)

def main():
    print("=" * 60)
    print("ezBookkeeping - ADDING DUMMY DATA")
    print("=" * 60)
    print(f"Server: {EZBOOKKEEPING_URL}")
    print(f"Transactions: {len(TRANSACTIONS)}")
    print("=" * 60)
    
    # Initialize MCP
    init = mcp_call("initialize", {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "dummy-data", "version": "1.0"}
    })
    print(f"✓ Connected to {init.get('result', {}).get('serverInfo', {}).get('name', 'ezBookkeeping')}")
    print()
    
    successful = 0
    failed = 0
    
    for i, trans in enumerate(TRANSACTIONS, 1):
        try:
            result = add_transaction(trans)
            if result.get("result", {}).get("content"):
                content = result["result"]["content"][0].get("text", "")
                if "success" in content.lower() or '"success":true' in content:
                    successful += 1
                    print(f"✓ {i}. {trans['comment'][:40]} - {trans['amount']} SAR")
                else:
                    failed += 1
                    print(f"✗ {i}. {trans['comment'][:40]} - Error")
            else:
                failed += 1
                print(f"✗ {i}. Error: {result}")
        except Exception as e:
            failed += 1
            print(f"✗ {i}. Exception: {e}")
    
    print()
    print("=" * 60)
    print(f"COMPLETE! ✓ {successful} / ✗ {failed}")
    print("=" * 60)

if __name__ == "__main__":
    main()
