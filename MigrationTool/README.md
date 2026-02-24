# Selenium to Playwright Migration Tool

Converts **Selenium + TestNG** Java code to **Playwright + TestNG** Java code automatically.

## Quick Start

### Migrate entire project:
```bash
cd MigrationTool
python migrate.py --source ../src --output ../playwright_output
```

### Migrate a single file:
```bash
python migrate.py --file ../src/test/java/com/automation/base/BaseTest.java --output ./out
```

### Dry run (preview changes without writing):
```bash
python migrate.py --dry-run --source ../src
```

## What Gets Migrated

| Selenium | Playwright | Status |
|----------|-----------|--------|
| `WebDriver driver` | `Page page` | Auto |
| `By.id("x")` | `"#x"` | Auto |
| `By.cssSelector("x")` | `"x"` | Auto |
| `By.xpath("x")` | `"xpath=x"` | Auto |
| `By.name("x")` | `"[name='x']"` | Auto |
| `By.className("x")` | `".x"` | Auto |
| `By.tagName("x")` | `"x"` | Auto |
| `By.linkText("x")` | `"a:has-text('x')"` | Auto |
| `findElement(loc)` | `page.locator(loc)` | Auto |
| `findElements(loc)` | `page.locator(loc).all()` | Auto |
| `.sendKeys("text")` | `.fill("text")` | Auto |
| `.getText()` | `.textContent()` | Auto |
| `.isDisplayed()` | `.isVisible()` | Auto |
| `.isSelected()` | `.isChecked()` | Auto |
| `.clear()` | Removed (fill auto-clears) | Auto |
| `driver.get(url)` | `page.navigate(url)` | Auto |
| `driver.getTitle()` | `page.title()` | Auto |
| `driver.getCurrentUrl()` | `page.url()` | Auto |
| `WebDriverWait + ExpectedConditions` | `page.locator().waitFor()` | Auto |
| `Select` dropdown | `selectOption()` | Auto |
| `Alert` handling | `page.onDialog()` | Manual Review |
| `ChromeDriver/FirefoxDriver` | `playwright.chromium()/firefox()` | Auto (BaseTest) |
| `WebDriverManager` | Removed (Playwright manages browsers) | Auto |
| `pom.xml` | New Playwright pom.xml generated | Auto |

## Output Structure

```
playwright_output/
├── pom.xml                    (new Playwright-compatible pom)
├── testng.xml                 (copied)
├── config.properties          (copied)
├── MIGRATION_REPORT.txt       (detailed change log)
└── src/
    ├── main/java/...          (migrated page objects & utils)
    └── test/java/...          (migrated tests & base)
```

## Post-Migration Steps

1. **Install Playwright browsers:**
   ```bash
   mvn exec:java -e -D exec.mainClass=com.microsoft.playwright.CLI -D exec.args="install"
   ```

2. **Review warnings** in `MIGRATION_REPORT.txt` — especially Alert/Dialog handling.

3. **Run tests:**
   ```bash
   mvn clean test
   ```

## Requirements
- Python 3.7+
- No external dependencies
