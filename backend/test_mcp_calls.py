
import asyncio
from mcp import Client


async def main():
    async with Client("http://127.0.0.1:8001/mcp") as client:

        # Test 1: Issue classification
        print("\n--- TEST 1: ISSUE CLASSIFICATION ---")

        result = await client.call_tool(
            "classify_vehicle_issue",
            {"issue_description": "My bike brakes are not working"}
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

        # Test 2: Service recommendation
        print("\n--- TEST 2: SERVICE RECOMMENDATION ---")

        result = await client.call_tool(
            "get_service_recommendation",
            {"issue_category": "brake"}
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

                # Test 3: Find service centres
        print("\n--- TEST 3: SERVICE CENTRE SEARCH ---")

        result = await client.call_tool(
            "find_service_centres",
            {"query": "Vasai"}
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

                # Test 4: Check available service slots
        print("\n--- TEST 4: SERVICE SLOT AVAILABILITY ---")

        result = await client.call_tool(
            "check_service_slots",
            {
                "centre_id": 1,
                "service_date": "2026-12-10"
            }
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

                # Test 5: Book vehicle service
        print("\n--- TEST 5: BOOK VEHICLE SERVICE ---")

        result = await client.call_tool(
            "book_vehicle_service",
            {
                "customer_id": 1,
                "vehicle_id": 1,
                "centre_id": 1,
                "slot_id": 2,
                "service_category": "General Servicing",
                "issue_description": "Regular car maintenance"
            }
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

                # Test 6: Reschedule appointment 1 to slot 3
        print("\n--- TEST 6: RESCHEDULE BOOKING ---")

        result = await client.call_tool(
            "reschedule_booking",
            {
                "appointment_id": 1,
                "new_slot_id": 3
            }
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

        # Test 7: Cancel appointment 1
        print("\n--- TEST 7: CANCEL BOOKING ---")

        result = await client.call_tool(
            "cancel_booking",
            {"appointment_id": 1}
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
