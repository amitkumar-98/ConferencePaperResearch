"""
╔══════════════════════════════════════════════════════════════════════╗
║        SELENIUM TO PLAYWRIGHT MIGRATION TOOL (Java)                ║
║        Converts Selenium + TestNG code to Playwright + TestNG      ║
╚══════════════════════════════════════════════════════════════════════╝

Usage:
    python migrate.py --source <selenium_project_dir> --output <playwright_output_dir>
    python migrate.py --source ../src --output ../playwright_output
    python migrate.py --file <single_java_file> --output <output_dir>
    python migrate.py --dry-run --source ../src    (preview changes without writing)

Author: Migration Tool v1.0
"""

import os
import re
import sys
import json
import shutil
import argparse
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# ─────────────────────────────────────────────────
#  LOGGING SETUP
# ─────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("migration_report.log", mode="w", encoding="utf-8"),
    ],
)
logger = logging.getLogger("MigrationTool")


# ─────────────────────────────────────────────────
#  MIGRATION REPORT TRACKER
# ─────────────────────────────────────────────────
class MigrationReport:
    """Tracks all changes made during migration for reporting."""

    def __init__(self):
        self.files_processed: int = 0
        self.files_modified: int = 0
        self.files_skipped: int = 0
        self.total_changes: int = 0
        self.changes_per_file: Dict[str, List[str]] = {}
        self.warnings: List[str] = []
        self.errors: List[str] = []
        self.start_time = datetime.now()

    def add_change(self, filepath: str, description: str):
        if filepath not in self.changes_per_file:
            self.changes_per_file[filepath] = []
        self.changes_per_file[filepath].append(description)
        self.total_changes += 1

    def add_warning(self, msg: str):
        self.warnings.append(msg)
        logger.warning(msg)

    def add_error(self, msg: str):
        self.errors.append(msg)
        logger.error(msg)

    def print_report(self):
        elapsed = datetime.now() - self.start_time
        print("\n")
        print("╔══════════════════════════════════════════════════════════════════╗")
        print("║                   MIGRATION REPORT                             ║")
        print("╠══════════════════════════════════════════════════════════════════╣")
        print(f"║  Files Processed  : {self.files_processed}")
        print(f"║  Files Modified   : {self.files_modified}")
        print(f"║  Files Skipped    : {self.files_skipped}")
        print(f"║  Total Changes    : {self.total_changes}")
        print(f"║  Warnings         : {len(self.warnings)}")
        print(f"║  Errors           : {len(self.errors)}")
        print(f"║  Time Taken       : {elapsed.total_seconds():.2f}s")
        print("╠══════════════════════════════════════════════════════════════════╣")

        if self.changes_per_file:
            print("║  CHANGES BY FILE:")
            for filepath, changes in self.changes_per_file.items():
                short_path = os.path.basename(filepath)
                print(f"║  ┌─ {short_path} ({len(changes)} changes)")
                for change in changes:
                    print(f"║  │   • {change}")
                print(f"║  └────────────────────────────────────────")

        if self.warnings:
            print("║")
            print("║  ⚠ WARNINGS (manual review needed):")
            for w in self.warnings:
                print(f"║    • {w}")

        if self.errors:
            print("║")
            print("║  ✗ ERRORS:")
            for e in self.errors:
                print(f"║    • {e}")

        print("╚══════════════════════════════════════════════════════════════════╝")


# ─────────────────────────────────────────────────
#  CORE MIGRATION ENGINE
# ─────────────────────────────────────────────────
class SeleniumToPlaywrightMigrator:
    """Main migration engine that transforms Selenium Java code to Playwright Java."""

    def __init__(self, report: MigrationReport):
        self.report = report
        self._load_mappings()

    def _load_mappings(self):
        """Load mapping config from JSON file if available, else use defaults."""
        mappings_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mappings.json")
        if os.path.exists(mappings_file):
            with open(mappings_file, "r") as f:
                self.mappings = json.load(f)
            logger.info(f"Loaded mappings from {mappings_file}")
        else:
            logger.warning("mappings.json not found, using built-in defaults")
            self.mappings = {}

    # ─────────────────────────────────────────
    #  DETECT FILE TYPE
    # ─────────────────────────────────────────
    def detect_file_type(self, content: str, filepath: str) -> str:
        """Detect if file is BaseTest, Page Object, Test class, or Utility."""
        filename = os.path.basename(filepath)

        if "BaseTest" in filename:
            return "BASE_TEST"
        elif "extends BaseTest" in content or "@Test" in content:
            return "TEST_CLASS"
        elif "WebDriver" in content and ("By." in content or "findElement" in content):
            return "PAGE_OBJECT"
        elif "WebDriver" in content:
            return "UTILITY"
        else:
            return "OTHER"

    # ─────────────────────────────────────────
    #  MAIN MIGRATION ENTRY POINT
    # ─────────────────────────────────────────
    def migrate_file(self, content: str, filepath: str) -> str:
        """Migrate a single Java file from Selenium to Playwright."""
        file_type = self.detect_file_type(content, filepath)
        logger.info(f"Migrating [{file_type}]: {os.path.basename(filepath)}")

        if file_type == "OTHER":
            self.report.files_skipped += 1
            logger.info(f"  Skipping (no Selenium code detected): {filepath}")
            return content

        original = content

        if file_type == "BASE_TEST":
            content = self._migrate_base_test(content, filepath)
        elif file_type == "PAGE_OBJECT":
            content = self._migrate_page_object(content, filepath)
        elif file_type == "TEST_CLASS":
            content = self._migrate_test_class(content, filepath)
        elif file_type == "UTILITY":
            content = self._migrate_utility(content, filepath)

        if content != original:
            self.report.files_modified += 1

        self.report.files_processed += 1
        return content

    # ─────────────────────────────────────────
    #  BASE TEST MIGRATION
    # ─────────────────────────────────────────
    def _migrate_base_test(self, content: str, filepath: str) -> str:
        """Transform BaseTest from Selenium WebDriver to Playwright Browser/Page."""

        new_content = self._generate_playwright_base_test(content)
        self.report.add_change(filepath, "Completely rewritten BaseTest for Playwright (Browser, BrowserContext, Page lifecycle)")
        return new_content

    def _generate_playwright_base_test(self, original: str) -> str:
        """Generate a complete Playwright BaseTest replacement."""

        # Extract package statement
        package_match = re.search(r"^(package\s+[\w.]+;)", original, re.MULTILINE)
        package_line = package_match.group(1) if package_match else "package com.automation.base;"

        return f"""{package_line}

import com.automation.utils.ConfigReader;
import com.microsoft.playwright.Browser;
import com.microsoft.playwright.BrowserContext;
import com.microsoft.playwright.BrowserType;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Playwright;
import org.testng.annotations.AfterMethod;
import org.testng.annotations.BeforeMethod;

public class BaseTest {{

    protected Playwright playwright;
    protected Browser browser;
    protected BrowserContext context;
    protected Page page;

    @BeforeMethod
    public void setUp() {{
        playwright = Playwright.create();

        String browserName = ConfigReader.getBrowser().toLowerCase();
        BrowserType.LaunchOptions launchOptions = new BrowserType.LaunchOptions()
                .setHeadless(false);

        switch (browserName) {{
            case "chrome":
            case "chromium":
                browser = playwright.chromium().launch(launchOptions);
                break;
            case "firefox":
                browser = playwright.firefox().launch(launchOptions);
                break;
            case "edge":
            case "msedge":
                browser = playwright.chromium().launch(launchOptions.setChannel("msedge"));
                break;
            default:
                throw new RuntimeException("Browser '" + browserName + "' is not supported.");
        }}

        Browser.NewContextOptions contextOptions = new Browser.NewContextOptions()
                .setViewportSize(1920, 1080);
        context = browser.newContext(contextOptions);

        // Set default timeout (equivalent to implicit wait)
        page = context.newPage();
        page.setDefaultTimeout(ConfigReader.getImplicitWait() * 1000);
        page.setDefaultNavigationTimeout(ConfigReader.getPageLoadTimeout() * 1000);
    }}

    @AfterMethod
    public void tearDown() {{
        if (page != null) {{
            page.close();
        }}
        if (context != null) {{
            context.close();
        }}
        if (browser != null) {{
            browser.close();
        }}
        if (playwright != null) {{
            playwright.close();
        }}
    }}

    protected void navigateTo(String path) {{
        page.navigate(ConfigReader.getBaseUrl() + path);
    }}
}}
"""

    # ─────────────────────────────────────────
    #  PAGE OBJECT MIGRATION
    # ─────────────────────────────────────────
    def _migrate_page_object(self, content: str, filepath: str) -> str:
        """Transform Page Object classes from Selenium to Playwright."""

        # Step 1: Migrate imports
        content = self._migrate_imports_page_object(content, filepath)

        # Step 2: Detect if this page has Alert handling
        has_alerts = "Alert" in content or "switchTo().alert()" in content
        has_select = "new Select(" in content or "Select select" in content

        # Step 3: Change WebDriver field to Page
        content = self._replace_driver_field(content, filepath)

        # Step 4: Migrate locator declarations (By.xxx -> String selectors)
        content = self._migrate_locator_declarations(content, filepath)

        # Step 5: Migrate findElement / findElements calls
        content = self._migrate_find_element_calls(content, filepath)

        # Step 6: Migrate element actions
        content = self._migrate_element_actions(content, filepath)

        # Step 7: Migrate Select dropdown handling
        if has_select:
            content = self._migrate_select_handling(content, filepath)

        # Step 8: Migrate Alert handling
        if has_alerts:
            content = self._migrate_alert_handling(content, filepath)

        # Step 9: Migrate explicit waits
        content = self._migrate_explicit_waits(content, filepath)

        # Step 10: Migrate driver-level actions
        content = self._migrate_driver_actions(content, filepath)

        return content

    # ─────────────────────────────────────────
    #  TEST CLASS MIGRATION
    # ─────────────────────────────────────────
    def _migrate_test_class(self, content: str, filepath: str) -> str:
        """Transform test classes - mainly constructor args (driver -> page)."""

        # Replace `new XxxPage(driver)` with `new XxxPage(page)`
        content = re.sub(
            r"new\s+(\w+Page)\(driver\)",
            r"new \1(page)",
            content,
        )
        if "new" in content and "Page(page)" in content:
            self.report.add_change(filepath, "Changed Page Object constructors: driver -> page")

        # Replace any direct driver calls in tests
        content = self._migrate_driver_actions(content, filepath)

        return content

    # ─────────────────────────────────────────
    #  UTILITY FILE MIGRATION
    # ─────────────────────────────────────────
    def _migrate_utility(self, content: str, filepath: str) -> str:
        """Migrate utility files - mainly import changes."""
        content = self._migrate_imports_page_object(content, filepath)
        content = self._replace_driver_field(content, filepath)
        return content

    # ═════════════════════════════════════════
    #  TRANSFORMATION HELPERS
    # ═════════════════════════════════════════

    def _migrate_imports_page_object(self, content: str, filepath: str) -> str:
        """Replace Selenium imports with Playwright imports for page objects."""

        replacements = {
            r"import\s+org\.openqa\.selenium\.WebDriver;\n?": "import com.microsoft.playwright.Page;\n",
            r"import\s+org\.openqa\.selenium\.WebElement;\n?": "import com.microsoft.playwright.Locator;\n",
            r"import\s+org\.openqa\.selenium\.By;\n?": "",
            r"import\s+org\.openqa\.selenium\.Alert;\n?": "",
            r"import\s+org\.openqa\.selenium\.support\.ui\.Select;\n?": "import com.microsoft.playwright.options.SelectOption;\n",
            r"import\s+org\.openqa\.selenium\.support\.ui\.WebDriverWait;\n?": "",
            r"import\s+org\.openqa\.selenium\.support\.ui\.ExpectedConditions;\n?": "",
            r"import\s+java\.time\.Duration;\n?": "",
        }

        for pattern, replacement in replacements.items():
            if re.search(pattern, content):
                content = re.sub(pattern, replacement, content)
                self.report.add_change(filepath, f"Import replaced: {pattern.split('selenium.')[-1][:40]}...")

        # Clean up duplicate empty lines from removed imports
        content = re.sub(r"\n{3,}", "\n\n", content)

        return content

    def _replace_driver_field(self, content: str, filepath: str) -> str:
        """Replace 'WebDriver driver' field and constructor param with 'Page page'."""

        # Field declaration
        if re.search(r"private\s+WebDriver\s+driver;", content):
            content = re.sub(r"private\s+WebDriver\s+driver;", "private Page page;", content)
            self.report.add_change(filepath, "Field: WebDriver driver -> Page page")

        # Constructor parameter
        content = re.sub(
            r"(public\s+\w+)\(WebDriver\s+driver\)",
            r"\1(Page page)",
            content,
        )

        # Constructor body assignment
        content = re.sub(r"this\.driver\s*=\s*driver;", "this.page = page;", content)

        # All other 'driver.' references -> 'page.'
        content = re.sub(r"\bdriver\.", "page.", content)
        if "page." in content:
            self.report.add_change(filepath, "All driver. references -> page.")

        return content

    def _migrate_locator_declarations(self, content: str, filepath: str) -> str:
        """Convert By.xxx locator declarations to String selectors."""

        locator_patterns = [
            # By.id("xxx") -> "#xxx"
            (r'private\s+By\s+(\w+)\s*=\s*By\.id\("([^"]+)"\);',
             r'private String \1 = "#\2";'),

            # By.cssSelector("xxx") -> "xxx"
            (r'private\s+By\s+(\w+)\s*=\s*By\.cssSelector\("([^"]+)"\);',
             r'private String \1 = "\2";'),

            # By.xpath("xxx") -> "xpath=xxx"
            (r'private\s+By\s+(\w+)\s*=\s*By\.xpath\("([^"]+)"\);',
             r'private String \1 = "xpath=\2";'),

            # By.name("xxx") -> "[name='xxx']"
            (r'private\s+By\s+(\w+)\s*=\s*By\.name\("([^"]+)"\);',
             r"private String \1 = \"[name='\2']\";"),

            # By.className("xxx") -> ".xxx"
            (r'private\s+By\s+(\w+)\s*=\s*By\.className\("([^"]+)"\);',
             r'private String \1 = ".\2";'),

            # By.tagName("xxx") -> "xxx"
            (r'private\s+By\s+(\w+)\s*=\s*By\.tagName\("([^"]+)"\);',
             r'private String \1 = "\2";'),

            # By.linkText("xxx") -> "a:has-text('xxx')" (more precise than text=)
            (r'private\s+By\s+(\w+)\s*=\s*By\.linkText\("([^"]+)"\);',
             r'private String \1 = "a:has-text(\'\2\')";'),

            # By.partialLinkText("xxx") -> "a:has-text('xxx')"
            (r'private\s+By\s+(\w+)\s*=\s*By\.partialLinkText\("([^"]+)"\);',
             r'private String \1 = "a:has-text(\'\2\')";'),
        ]

        for pattern, replacement in locator_patterns:
            matches = re.findall(pattern, content)
            if matches:
                content = re.sub(pattern, replacement, content)
                self.report.add_change(filepath, f"Locator declarations: By.xxx -> String ({len(matches)} locators)")

        return content

    def _migrate_find_element_calls(self, content: str, filepath: str) -> str:
        """Convert findElement(locator) to page.locator(locator)."""

        # page.findElement(varName) -> page.locator(varName)
        pattern = r"page\.findElement\((\w+)\)"
        if re.search(pattern, content):
            content = re.sub(pattern, r"page.locator(\1)", content)
            self.report.add_change(filepath, "findElement(x) -> page.locator(x)")

        # page.findElements(varName) -> page.locator(varName).all()
        pattern2 = r"page\.findElements\((\w+)\)"
        if re.search(pattern2, content):
            content = re.sub(pattern2, r"page.locator(\1).all()", content)
            self.report.add_change(filepath, "findElements(x) -> page.locator(x).all()")

        # Inline By.xxx calls: page.findElement(By.id("xxx")) -> page.locator("#xxx")
        inline_patterns = [
            (r'page\.findElement\(By\.id\("([^"]+)"\)\)', r'page.locator("#\1")'),
            (r'page\.findElement\(By\.cssSelector\("([^"]+)"\)\)', r'page.locator("\1")'),
            (r'page\.findElement\(By\.xpath\("([^"]+)"\)\)', r'page.locator("xpath=\1")'),
            (r'page\.findElement\(By\.name\("([^"]+)"\)\)', r"page.locator(\"[name='\1']\")"),
            (r'page\.findElement\(By\.tagName\("([^"]+)"\)\)', r'page.locator("\1")'),
            (r'page\.findElement\(By\.className\("([^"]+)"\)\)', r'page.locator(".\1")'),
            (r'page\.findElement\(By\.linkText\("([^"]+)"\)\)', r'page.getByText("\1")'),
        ]
        for pat, repl in inline_patterns:
            if re.search(pat, content):
                content = re.sub(pat, repl, content)
                self.report.add_change(filepath, "Inline By.xxx in findElement -> page.locator()")

        return content

    def _migrate_element_actions(self, content: str, filepath: str) -> str:
        """Convert Selenium element actions to Playwright equivalents."""

        action_replacements = [
            # .sendKeys("xxx") -> .fill("xxx")
            (r"\.sendKeys\(", ".fill(", "sendKeys -> fill"),

            # .getText() -> .textContent()
            (r"\.getText\(\)", ".textContent()", "getText() -> textContent()"),

            # .isDisplayed() -> .isVisible()
            (r"\.isDisplayed\(\)", ".isVisible()", "isDisplayed() -> isVisible()"),

            # .isSelected() -> .isChecked()
            (r"\.isSelected\(\)", ".isChecked()", "isSelected() -> isChecked()"),

            # .clear() then .fill() - Playwright fill() auto-clears, so remove .clear() lines
            # We handle this specially below
        ]

        for pattern, replacement, desc in action_replacements:
            if re.search(re.escape(pattern) if not pattern.startswith("\\.") else pattern, content):
                content = re.sub(pattern, replacement, content)
                self.report.add_change(filepath, desc)

        # Remove standalone .clear() calls since Playwright's fill() auto-clears
        clear_pattern = r"\s*page\.locator\(\w+\)\.clear\(\);\n?"
        if re.search(clear_pattern, content):
            content = re.sub(clear_pattern, "\n", content)
            self.report.add_change(filepath, "Removed .clear() calls (Playwright fill() auto-clears)")

        return content

    def _migrate_select_handling(self, content: str, filepath: str) -> str:
        """Convert Selenium Select class usage to Playwright selectOption."""

        # Pattern: Select select = new Select(page.locator(xxx));
        # select.selectByVisibleText("yyy");
        # -> page.locator(xxx).selectOption("yyy");

        # Remove Select object creation lines and transform usage
        # First, find what locator variable is used with Select
        select_creation = re.findall(
            r'(?:Select\s+)?(\w+)\s*=\s*new\s+Select\(page\.locator\((\w+)\)\);',
            content,
        )

        for select_var, locator_var in select_creation:
            # selectByVisibleText
            content = re.sub(
                rf'{select_var}\.selectByVisibleText\(([^)]+)\);',
                rf'page.locator({locator_var}).selectOption(\1);',
                content,
            )
            self.report.add_change(filepath, f"selectByVisibleText -> selectOption (locator: {locator_var})")

            # selectByValue
            content = re.sub(
                rf'{select_var}\.selectByValue\(([^)]+)\);',
                rf'page.locator({locator_var}).selectOption(new SelectOption().setValue(\1));',
                content,
            )

            # getFirstSelectedOption().getText()
            content = re.sub(
                rf'{select_var}\.getFirstSelectedOption\(\)\.textContent\(\)',
                rf'page.locator({locator_var}).inputValue()',
                content,
            )

            # getOptions() - get all option texts
            content = re.sub(
                rf'{select_var}\.getOptions\(\)\.stream\(\)\s*\n?\s*\.map\(WebElement::textContent\)\s*\n?\s*\.collect\(Collectors\.toList\(\)\)',
                rf'page.locator({locator_var} + " option").allTextContents()',
                content,
            )

            # Also try the already-migrated version of getText -> textContent
            content = re.sub(
                rf'{select_var}\.getFirstSelectedOption\(\)\.getText\(\)',
                rf'page.locator({locator_var}).inputValue()',
                content,
            )

        # Remove the Select creation lines
        content = re.sub(
            r'\s*(?:Select\s+)?\w+\s*=\s*new\s+Select\(page\.locator\(\w+\)\);\n',
            '\n',
            content,
        )

        # Handle getOptions with Locator reference
        # map(WebElement::getText) might already be textContent
        content = re.sub(
            r'\.stream\(\)\s*\n?\s*\.map\(Locator::textContent\)\s*\n?\s*\.collect\(Collectors\.toList\(\)\)',
            '.allTextContents()',
            content,
        )

        # Remove Select import if still present
        content = re.sub(r'import\s+com\.microsoft\.playwright\.options\.SelectOption;\n', '', content)
        # Re-add it only if SelectOption is actually used
        if "SelectOption" in content:
            content = re.sub(
                r'(import\s+com\.microsoft\.playwright\.Page;)',
                r'\1\nimport com.microsoft.playwright.options.SelectOption;',
                content
            )

        # Clean WebElement import if no longer needed
        if "Locator" not in content or ("Locator" in content and content.count("Locator") <= 1):
            content = re.sub(r'import\s+com\.microsoft\.playwright\.Locator;\n?', '', content)

        self.report.add_change(filepath, "Select dropdown handling migrated to Playwright")
        return content

    def _migrate_alert_handling(self, content: str, filepath: str) -> str:
        """Convert Selenium Alert handling to Playwright Dialog handling."""

        # Playwright handles dialogs differently - you register a handler BEFORE the action triggers it.
        # This requires structural changes, so we flag for manual review AND provide the conversion.

        # Pattern: Alert alert = page.switchTo().alert();
        # Remove switchTo().alert() patterns
        content = re.sub(r'\s*Alert\s+\w+\s*=\s*page\.switchTo\(\)\.alert\(\);\n?', '\n', content)

        # alert.getText() -> needs dialog handler (manual review)
        # alert.accept() -> dialog.accept()
        # alert.dismiss() -> dialog.dismiss()
        # alert.sendKeys("text") -> dialog.accept("text")

        # Replace direct switchTo().alert() chains
        content = re.sub(r'page\.switchTo\(\)\.alert\(\)\.accept\(\)', 'page.onceDialog(dialog -> dialog.accept())', content)
        content = re.sub(r'page\.switchTo\(\)\.alert\(\)\.dismiss\(\)', 'page.onceDialog(dialog -> dialog.dismiss())', content)

        # Replace alert variable method calls
        content = re.sub(r'(\w+)\.accept\(\);', r'// Alert accepted via dialog handler', content)
        content = re.sub(r'(\w+)\.dismiss\(\);', r'// Alert dismissed via dialog handler', content)

        self.report.add_warning(
            f"{os.path.basename(filepath)}: Alert/Dialog handling requires manual review. "
            "Playwright uses event-based dialog handling (page.onDialog) instead of switchTo().alert()."
        )
        self.report.add_change(filepath, "Alert handling flagged for manual review (Playwright uses page.onDialog)")

        return content

    def _migrate_explicit_waits(self, content: str, filepath: str) -> str:
        """Convert WebDriverWait/ExpectedConditions to Playwright auto-wait or waitFor."""

        # WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(15));
        # wait.until(ExpectedConditions.visibilityOfElementLocated(locator));
        # -> page.locator(locator).waitFor();  (Playwright auto-waits)

        # Remove WebDriverWait creation lines
        content = re.sub(
            r'\s*WebDriverWait\s+\w+\s*=\s*new\s+WebDriverWait\(page,\s*Duration\.ofSeconds\(\d+\)\);\n?',
            '\n',
            content,
        )

        # wait.until(ExpectedConditions.visibilityOfElementLocated(xxx));
        # -> page.locator(xxx).waitFor();
        content = re.sub(
            r'\s*\w+\.until\(ExpectedConditions\.visibilityOfElementLocated\((\w+)\)\);',
            r'\n        page.locator(\1).waitFor();',
            content,
        )

        # wait.until(ExpectedConditions.elementToBeClickable(xxx));
        content = re.sub(
            r'\s*\w+\.until\(ExpectedConditions\.elementToBeClickable\((\w+)\)\);',
            r'\n        page.locator(\1).waitFor();',
            content,
        )

        # wait.until(ExpectedConditions.presenceOfElementLocated(xxx));
        content = re.sub(
            r'\s*\w+\.until\(ExpectedConditions\.presenceOfElementLocated\((\w+)\)\);',
            r'\n        page.locator(\1).waitFor();',
            content,
        )

        if "waitFor" in content:
            self.report.add_change(filepath, "Explicit waits -> Playwright waitFor()")

        return content

    def _migrate_driver_actions(self, content: str, filepath: str) -> str:
        """Convert driver-level actions (navigate, title, etc.)."""

        driver_replacements = [
            (r"page\.get\(", "page.navigate(", "driver.get() -> page.navigate()"),
            (r"page\.getTitle\(\)", "page.title()", "getTitle() -> title()"),
            (r"page\.getCurrentUrl\(\)", "page.url()", "getCurrentUrl() -> url()"),
            (r"page\.getPageSource\(\)", "page.content()", "getPageSource() -> content()"),
            (r"page\.navigate\(\)\.back\(\)", "page.goBack()", "navigate().back() -> goBack()"),
            (r"page\.navigate\(\)\.forward\(\)", "page.goForward()", "navigate().forward() -> goForward()"),
            (r"page\.navigate\(\)\.refresh\(\)", "page.reload()", "navigate().refresh() -> reload()"),
        ]

        for pattern, replacement, desc in driver_replacements:
            if re.search(pattern, content):
                content = re.sub(pattern, replacement, content)
                self.report.add_change(filepath, desc)

        return content


# ─────────────────────────────────────────────────
#  POM.XML GENERATOR
# ─────────────────────────────────────────────────
def generate_playwright_pom(source_pom_path: str, output_path: str, report: MigrationReport):
    """Read existing pom.xml and generate a Playwright-compatible version."""

    playwright_pom = """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
                             http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.automation</groupId>
    <artifactId>playwright-testng-framework</artifactId>
    <version>1.0-SNAPSHOT</version>
    <packaging>jar</packaging>

    <name>Playwright TestNG Automation Framework (Migrated from Selenium)</name>

    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
        <playwright.version>1.41.0</playwright.version>
        <testng.version>7.9.0</testng.version>
    </properties>

    <dependencies>
        <!-- Microsoft Playwright -->
        <dependency>
            <groupId>com.microsoft.playwright</groupId>
            <artifactId>playwright</artifactId>
            <version>${playwright.version}</version>
        </dependency>

        <!-- TestNG -->
        <dependency>
            <groupId>org.testng</groupId>
            <artifactId>testng</artifactId>
            <version>${testng.version}</version>
            <scope>test</scope>
        </dependency>

        <!-- Log4j2 for logging -->
        <dependency>
            <groupId>org.apache.logging.log4j</groupId>
            <artifactId>log4j-core</artifactId>
            <version>2.23.0</version>
        </dependency>
        <dependency>
            <groupId>org.apache.logging.log4j</groupId>
            <artifactId>log4j-api</artifactId>
            <version>2.23.0</version>
        </dependency>

        <!-- OSHI for system resource monitoring -->
        <dependency>
            <groupId>com.github.oshi</groupId>
            <artifactId>oshi-core</artifactId>
            <version>6.4.13</version>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-surefire-plugin</artifactId>
                <version>3.2.5</version>
                <configuration>
                    <suiteXmlFiles>
                        <suiteXmlFile>testng.xml</suiteXmlFile>
                    </suiteXmlFiles>
                </configuration>
            </plugin>

            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.12.1</version>
                <configuration>
                    <source>11</source>
                    <target>11</target>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>
"""

    pom_output = os.path.join(output_path, "pom.xml")
    with open(pom_output, "w", encoding="utf-8") as f:
        f.write(playwright_pom)

    report.add_change("pom.xml", "Generated Playwright pom.xml (selenium/webdrivermanager removed, playwright added)")
    logger.info(f"Generated Playwright pom.xml -> {pom_output}")


# ─────────────────────────────────────────────────
#  FILE WALKER & ORCHESTRATOR
# ─────────────────────────────────────────────────
def migrate_project(source_dir: str, output_dir: str, dry_run: bool = False):
    """Walk through all Java files in source and migrate them."""

    report = MigrationReport()
    migrator = SeleniumToPlaywrightMigrator(report)

    source_path = Path(source_dir).resolve()
    output_path = Path(output_dir).resolve()

    if not source_path.exists():
        logger.error(f"Source directory does not exist: {source_path}")
        sys.exit(1)

    logger.info("╔══════════════════════════════════════════════════════════════════╗")
    logger.info("║     SELENIUM → PLAYWRIGHT MIGRATION TOOL                       ║")
    logger.info("╠══════════════════════════════════════════════════════════════════╣")
    logger.info(f"║  Source : {source_path}")
    logger.info(f"║  Output : {output_path}")
    logger.info(f"║  Mode   : {'DRY RUN (no files written)' if dry_run else 'LIVE MIGRATION'}")
    logger.info("╚══════════════════════════════════════════════════════════════════╝\n")

    # Create output directory
    if not dry_run:
        output_path.mkdir(parents=True, exist_ok=True)

    # Find all Java files
    java_files = list(source_path.rglob("*.java"))
    logger.info(f"Found {len(java_files)} Java files to process.\n")

    # Check for pom.xml at project root (parent of src)
    project_root = source_path
    if "src" in str(source_path):
        project_root = source_path
        while project_root.name != "src" and project_root != project_root.parent:
            project_root = project_root.parent
        project_root = project_root.parent

    pom_path = project_root / "pom.xml"
    if pom_path.exists() and not dry_run:
        generate_playwright_pom(str(pom_path), str(output_path), report)

    # Copy non-Java files (testng.xml, properties, log4j2.xml, etc.)
    if not dry_run:
        for ext in ["*.xml", "*.properties"]:
            for f in source_path.rglob(ext):
                relative = f.relative_to(source_path)
                dest = output_path / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest)
                logger.info(f"Copied: {relative}")

        # Also copy testng.xml and config from project root if source is 'src'
        for root_file in ["testng.xml", "config.properties"]:
            src_file = project_root / root_file
            if src_file.exists():
                shutil.copy2(src_file, output_path / root_file)
                logger.info(f"Copied root file: {root_file}")

    # Process each Java file
    for java_file in java_files:
        relative_path = java_file.relative_to(source_path)
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {relative_path}")
        logger.info(f"{'='*60}")

        try:
            with open(java_file, "r", encoding="utf-8") as f:
                original_content = f.read()

            migrated_content = migrator.migrate_file(original_content, str(java_file))

            if dry_run:
                if migrated_content != original_content:
                    logger.info(f"[DRY RUN] Would modify: {relative_path}")
                    # Show diff preview
                    _show_diff_preview(original_content, migrated_content, str(relative_path))
            else:
                dest_file = output_path / relative_path
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                with open(dest_file, "w", encoding="utf-8") as f:
                    f.write(migrated_content)
                logger.info(f"Written: {dest_file}")

        except Exception as e:
            report.add_error(f"Failed to process {relative_path}: {str(e)}")
            logger.exception(f"Error processing {java_file}")

    # Print final report
    report.print_report()

    # Save report to file
    if not dry_run:
        report_path = output_path / "MIGRATION_REPORT.txt"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(_generate_text_report(report))
        logger.info(f"\nDetailed report saved to: {report_path}")


def migrate_single_file(file_path: str, output_dir: str, dry_run: bool = False):
    """Migrate a single Java file."""

    report = MigrationReport()
    migrator = SeleniumToPlaywrightMigrator(report)

    file_path = Path(file_path).resolve()
    output_path = Path(output_dir).resolve()

    if not file_path.exists():
        logger.error(f"File does not exist: {file_path}")
        sys.exit(1)

    logger.info(f"Migrating single file: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    migrated = migrator.migrate_file(content, str(file_path))

    if dry_run:
        _show_diff_preview(content, migrated, str(file_path))
    else:
        output_path.mkdir(parents=True, exist_ok=True)
        dest = output_path / file_path.name
        with open(dest, "w", encoding="utf-8") as f:
            f.write(migrated)
        logger.info(f"Written: {dest}")

    report.print_report()


def _show_diff_preview(original: str, modified: str, filepath: str):
    """Show a simple diff preview between original and modified content."""
    orig_lines = original.splitlines()
    mod_lines = modified.splitlines()

    print(f"\n--- {filepath} (original)")
    print(f"+++ {filepath} (migrated)")

    max_lines = max(len(orig_lines), len(mod_lines))
    changes_shown = 0

    for i in range(max_lines):
        orig = orig_lines[i] if i < len(orig_lines) else ""
        mod = mod_lines[i] if i < len(mod_lines) else ""
        if orig != mod:
            if changes_shown < 30:  # Limit preview
                print(f"  L{i+1}:")
                if orig:
                    print(f"    - {orig}")
                if mod:
                    print(f"    + {mod}")
                changes_shown += 1

    if changes_shown == 0:
        print("  (no changes)")
    print()


def _generate_text_report(report: MigrationReport) -> str:
    """Generate a text version of the migration report."""
    lines = []
    lines.append("=" * 70)
    lines.append("SELENIUM TO PLAYWRIGHT MIGRATION REPORT")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 70)
    lines.append(f"Files Processed : {report.files_processed}")
    lines.append(f"Files Modified  : {report.files_modified}")
    lines.append(f"Files Skipped   : {report.files_skipped}")
    lines.append(f"Total Changes   : {report.total_changes}")
    lines.append("")

    if report.changes_per_file:
        lines.append("CHANGES BY FILE:")
        lines.append("-" * 50)
        for filepath, changes in report.changes_per_file.items():
            lines.append(f"\n  {os.path.basename(filepath)}:")
            for change in changes:
                lines.append(f"    - {change}")

    if report.warnings:
        lines.append("\n\nWARNINGS (Manual Review Required):")
        lines.append("-" * 50)
        for w in report.warnings:
            lines.append(f"  ⚠ {w}")

    if report.errors:
        lines.append("\n\nERRORS:")
        lines.append("-" * 50)
        for e in report.errors:
            lines.append(f"  ✗ {e}")

    lines.append("\n" + "=" * 70)
    lines.append("POST-MIGRATION STEPS:")
    lines.append("1. Install Playwright browsers: mvn exec:java -e -D exec.mainClass=com.microsoft.playwright.CLI -D exec.args=\"install\"")
    lines.append("2. Review all files marked with warnings above")
    lines.append("3. Alert/Dialog handling needs manual restructuring (Playwright uses event-based approach)")
    lines.append("4. Review Select/Dropdown migrations for correctness")
    lines.append("5. Run tests: mvn clean test")
    lines.append("=" * 70)

    return "\n".join(lines)


# ─────────────────────────────────────────────────
#  CLI ENTRY POINT
# ─────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Selenium to Playwright Migration Tool for Java",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python migrate.py --source ../src --output ../playwright_output
  python migrate.py --file ../src/test/java/com/automation/base/BaseTest.java --output ./out
  python migrate.py --dry-run --source ../src
        """,
    )

    parser.add_argument(
        "--source", "-s",
        help="Source directory containing Selenium Java files (usually the 'src' folder)",
    )
    parser.add_argument(
        "--file", "-f",
        help="Path to a single Java file to migrate",
    )
    parser.add_argument(
        "--output", "-o",
        default="./playwright_output",
        help="Output directory for migrated files (default: ./playwright_output)",
    )
    parser.add_argument(
        "--dry-run", "-d",
        action="store_true",
        help="Preview changes without writing files",
    )

    args = parser.parse_args()

    if not args.source and not args.file:
        parser.error("Either --source or --file must be specified")

    if args.file:
        migrate_single_file(args.file, args.output, args.dry_run)
    else:
        migrate_project(args.source, args.output, args.dry_run)


if __name__ == "__main__":
    main()
