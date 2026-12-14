
from modules.diagnostics.services import get_services

print("\n[OKU-RUZEN] WINDOWS SERVICES ANALYSIS")
print("=" * 60)

result = get_services(limit=30)

if result["status"] == "success":
    print("\nTekshiruv: MUVAFFAQIYATLI")
    print("Topilgan xizmatlar:", result["total"])

    for service in result["services"]:
        print("\n" + "-" * 60)
        print("Nomi:", service["display_name"])
        print("Service ID:", service["name"])
        print("Holati:", service["state"])
        print("Ishga tushish turi:", service["start_mode"])
        print("Hisob:", service["account"])
        print("Fayl manzili:", service["path"])

else:
    print("\nXATOLIK:", result["message"])
