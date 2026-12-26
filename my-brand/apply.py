#!/usr/bin/env python3
"""Apply the BevanTunes Android branding overlay to the current checkout."""

from pathlib import Path
import re
import shutil


ROOT = Path(__file__).resolve().parents[1]
OLD_PACKAGE = "com.meld.app"
NEW_PACKAGE = "com.bevan.tunes"


def read_target(relative_path: str) -> tuple[Path, str]:
    path = ROOT / relative_path
    if not path.is_file():
        raise SystemExit(f"Branding target is missing: {relative_path}")
    return path, path.read_text(encoding="utf-8")


def replace_expected(
    relative_path: str,
    old: str,
    new: str,
    expected_count: int = 1,
) -> None:
    path, content = read_target(relative_path)
    old_count = content.count(old)
    new_count = content.count(new)
    if old_count == expected_count and new_count == 0:
        content = content.replace(old, new)
        path.write_text(content, encoding="utf-8")
    elif old_count == 0 and new_count == expected_count:
        return
    else:
        raise SystemExit(
            f"Expected {expected_count} occurrence(s) of the branding target in "
            f"{relative_path}; found {old_count} original and {new_count} branded."
        )


def rebrand_manifest_authorities() -> None:
    relative_path = "androidApp/src/main/AndroidManifest.xml"
    path, content = read_target(relative_path)
    old_authority = re.compile(r'(android:authorities=")com\.meld\.app(?=\.)')
    content = old_authority.sub(rf"\g<1>{NEW_PACKAGE}", content)

    required_authorities = (
        f'android:authorities="${{applicationId}}.media-artwork"',
        f'android:authorities="${{applicationId}}.fileprovider"',
        f'android:authorities="${{applicationId}}.shizuku"',
    )
    for authority in required_authorities:
        if content.count(authority) != 1:
            raise SystemExit(f"Expected Android manifest authority is missing or changed: {authority}")
    if re.search(r'android:authorities="com\.meld\.app(?:\.|")', content):
        raise SystemExit("An official Meld package authority remains in AndroidManifest.xml")

    path.write_text(content, encoding="utf-8")


def copy_icons() -> None:
    source = ROOT / "my-brand/res"
    destination = ROOT / "androidApp/src/main/res"
    if not source.exists():
        return
    if not source.is_dir():
        raise SystemExit("Icon overlay must be a directory: my-brand/res")
    if not destination.is_dir():
        raise SystemExit("Android resource directory is missing: androidApp/src/main/res")
    shutil.copytree(source, destination, dirs_exist_ok=True)


def main() -> None:
    replace_expected(
        "androidApp/build.gradle.kts",
        'applicationId = "com.meld.app"',
        f'applicationId = "{NEW_PACKAGE}"',
    )
    replace_expected(
        "androidApp/build.gradle.kts",
        'applicationIdSuffix = ".debug"',
        'applicationIdSuffix = ""',
    )

    manifest = "androidApp/src/main/AndroidManifest.xml"
    shortcuts = "androidApp/src/main/res/xml-v25/shortcuts.xml"
    main_activity = "androidApp/src/main/kotlin/com/metrolist/android/MainActivity.kt"
    crash_handler = "androidApp/src/main/kotlin/com/metrolist/android/utils/CrashHandler.kt"
    action_prefix = f"{OLD_PACKAGE}.action."
    branded_action_prefix = f"{NEW_PACKAGE}.action."
    replace_expected(manifest, action_prefix, branded_action_prefix, expected_count=3)
    replace_expected(shortcuts, action_prefix, branded_action_prefix, expected_count=3)
    replace_expected(main_activity, action_prefix, branded_action_prefix, expected_count=2)
    replace_expected(crash_handler, action_prefix, branded_action_prefix)
    rebrand_manifest_authorities()

    replace_expected(
        "shared/src/commonMain/composeResources/values/strings.xml",
        '<string name="app_name" translatable="false">Meld</string>',
        '<string name="app_name" translatable="false">BevanTunes</string>',
    )
    replace_expected(
        "shared/src/commonMain/composeResources/values/strings.xml",
        '<string name="app_name_debug" translatable="false">Meld Debug</string>',
        '<string name="app_name_debug" translatable="false">BevanTunes</string>',
    )
    replace_expected(
        "shared/src/commonMain/kotlin/com/metrolist/shared/ui/theme/CommonTheme.kt",
        "val DefaultThemeColor = Color(0xFF6750A4)",
        "val DefaultThemeColor = Color(0xFFEC4899)",
    )
    replace_expected(
        "shared/src/commonMain/kotlin/com/metrolist/shared/settings/Settings.kt",
        "var materialYouEnabled by preference(true)",
        "var materialYouEnabled by preference(false)",
    )
    replace_expected(
        "androidApp/src/main/kotlin/com/metrolist/android/ui/theme/Theme.kt",
        "dynamicColor: Boolean = Build.VERSION.SDK_INT >= Build.VERSION_CODES.S,",
        "dynamicColor: Boolean = false,",
    )
    copy_icons()
    print("Applied BevanTunes Android branding.")


if __name__ == "__main__":
    main()
