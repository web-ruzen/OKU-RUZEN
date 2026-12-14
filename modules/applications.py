
import winreg


UNINSTALL_PATHS = [
    (winreg.HKEY_LOCAL_MACHINE,
     r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),

    (winreg.HKEY_LOCAL_MACHINE,
     r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),

    (winreg.HKEY_CURRENT_USER,
     r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
]


def get_installed_applications():
    applications = []
    seen = set()

    for hive, path in UNINSTALL_PATHS:
        try:
            with winreg.OpenKey(hive, path) as registry:
                count = winreg.QueryInfoKey(registry)[0]

                for index in range(count):
                    try:
                        subkey_name = winreg.EnumKey(
                            registry, index
                        )

                        with winreg.OpenKey(
                            registry, subkey_name
                        ) as app_key:

                            try:
                                name = winreg.QueryValueEx(
                                    app_key, "DisplayName"
                                )[0]
                            except OSError:
                                continue

                            if not isinstance(name, str) or not name.strip():
                                continue

                            name = name.strip()

                            if name.casefold() in seen:
                                continue

                            seen.add(name.casefold())

                            def read_value(key, value):
                                try:
                                    return winreg.QueryValueEx(
                                        key, value
                                    )[0]
                                except OSError:
                                    return "Unknown"

                            version = read_value(
                                app_key, "DisplayVersion"
                            )

                            publisher = read_value(
                                app_key, "Publisher"
                            )

                            applications.append({
                                "name": name,
                                "version": version,
                                "publisher": publisher
                            })

                    except OSError:
                        continue

        except OSError:
            continue

    applications.sort(
        key=lambda app: app["name"].casefold()
    )

    return applications
