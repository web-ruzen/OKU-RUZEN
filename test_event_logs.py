
from modules.diagnostics.event_logs import get_event_logs

print("\n[OKU-RUZEN] EVENT LOG ANALYSIS")
print("-" * 45)

result = get_event_logs(hours=72, limit=20)

if result["status"] == "success":
    print(f"\nTekshiruv: MUVAFFAQIYATLI")
    print(f"Jami hodisalar: {result['total']}")

    for event in result["events"]:
        print("\n" + "-" * 45)
        print("Vaqt:", event["time"])
        print("Event ID:", event["event_id"])
        print("Manba:", event["source"])
        print("Daraja:", event["level"])
        print("Xabar:", event["message"][:250])
else:
    print("\nXATOLIK:", result["message"])
