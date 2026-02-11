import asyncio
from datetime import datetime, timedelta

# Mocking the context for testing the logic
def quarter_start(dt: datetime) -> datetime:
    month = ((dt.month - 1) // 3) * 3 + 1
    return datetime(dt.year, month, 1)

def test_quarter_start():
    test_cases = [
        (datetime(2024, 2, 11), datetime(2024, 1, 1)),
        (datetime(2024, 5, 20), datetime(2024, 4, 1)),
        (datetime(2024, 8, 5), datetime(2024, 7, 1)),
        (datetime(2024, 11, 30), datetime(2024, 10, 1)),
    ]
    for dt, expected in test_cases:
        res = quarter_start(dt)
        print(f"Input: {dt}, Expected: {expected}, Result: {res}")
        assert res == expected

async def verify_logic_flow():
    print("Verifying logic flow...")
    test_quarter_start()
    print("Logic flow verification passed.")

if __name__ == "__main__":
    asyncio.run(verify_logic_flow())
