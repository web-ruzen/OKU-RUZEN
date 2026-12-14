
from modules.diagnostics.scheduled_tasks import get_scheduled_tasks

print("\n[OKU-RUZEN] SCHEDULED TASKS AUDIT")
print("=" * 55)

result = get_scheduled_tasks(limit=30)

if result["status"] == "success":
    print("\nTekshiruv: MUVAFFAQIYATLI")
    print("Topilgan vazifalar:", result["total"])

    for task in result["tasks"]:
        print("\n" + "-" * 55)
        print("Nomi:", task["name"])
        print("Joylashuvi:", task["path"])
        print("Holati:", task["state"])
        print("Amali:", task["actions"] or "Ko'rsatilmagan")
else:
    print("\nXATOLIK:", result["message"])
